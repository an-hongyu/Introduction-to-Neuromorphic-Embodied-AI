"""Pure gates run without ROS; integration acceptance must still run in Gazebo."""
from copy import deepcopy
from dataclasses import asdict
import math
import unittest

from neai_lidar_loop.model import ClosedLoop, LIF, Parameters, current_for_rate, forward_range, target_rate
from neai_lidar_loop.validation import assess


class NeuronTests(unittest.TestCase):
    def test_lab3_calibration_and_exact_interspike_interval(self):
        p = Parameters()
        for distance, rate in ((4, 14), (3, 23), (2, 32), (1, 41)):
            self.assertAlmostEqual(target_rate(distance), rate, places=12)
            current = current_for_rate(rate)
            self.assertGreater(current, p.leak_ns * (p.threshold_mv - p.rest_mv))
            neuron = LIF()
            events = []
            for step in range(3000):
                events.extend(neuron.step(current, step * p.dt_s, p.dt_s))
            self.assertGreater(len(events), 30)
            for a, b in zip(events, events[1:]):
                self.assertAlmostEqual(b - a, 1 / rate, places=10)
        silent = LIF()
        self.assertEqual(silent.step(100, 0, 2), [])
        self.assertLess(silent.voltage_mv, p.threshold_mv)

    def test_single_forward_ray_and_missing_data(self):
        self.assertEqual(forward_range([1, 2, 3, 4, 5], -.2, .1, .08, 5), 3)
        for center in (float('nan'), float('inf'), .01, 5.1):
            self.assertIsNone(forward_range([1, center, 1], -.1, .1, .08, 5))
        self.assertIsNone(forward_range([], -.1, .1, .08, 5))
        self.assertIsNone(forward_range([1, 2], .1, .1, .08, 5))
        self.assertIsNone(forward_range([1, 2], 0, 0, .08, 5))

    def test_invalid_model_configuration_fails(self):
        for options in ({'dt_s': 0}, {'tau_m_s': -1}, {'release_events': 20}, {'reset_mv': -64}, {'rate_gain_hz': 1000}):
            with self.assertRaises(ValueError):
                ClosedLoop(Parameters(**options))


def run_steps(model, start, stop, distance, scans=True):
    rows = []
    for tick in range(round(start * 100), round(stop * 100)):
        now = tick / 100
        if scans and tick % 5 == 0:
            model.receive_range(distance, now)
        rows.append(model.advance(now))
    return rows


class ControllerTests(unittest.TestCase):
    def test_event_window_changes_motor_and_stale_requires_new_window(self):
        model = ClosedLoop()
        far = run_steps(model, 0, 2, 4)
        self.assertTrue(all(row['cmd_linear_mps'] == row['cmd_angular_rps'] == 0 for row in far[:50]))
        self.assertEqual(far[-1]['mode'], 'forward')
        near = run_steps(model, 2, 3, 1)
        self.assertEqual(near[-1]['mode'], 'turning')
        self.assertGreaterEqual(near[-1]['event_count'], 17)
        far_again = run_steps(model, 3, 4, 4)
        self.assertEqual(far_again[-1]['mode'], 'forward')
        stale = run_steps(model, 4, 5, None, scans=False)
        self.assertEqual(stale[-1]['mode'], 'stale_scan')
        self.assertEqual(stale[-1]['event_count'], 0)
        self.assertEqual(stale[-1]['cmd_linear_mps'], 0)
        recovering = run_steps(model, 5, 6, 4)
        self.assertTrue(all(row['mode'] == 'warming_up' for row in recovering[:49]))
        self.assertEqual(recovering[-1]['mode'], 'forward')
        for row in far + near + far_again + stale + recovering:
            self.assertIn((row['cmd_linear_mps'], row['cmd_angular_rps']), ((0, 0), (.25, 0), (0, .8)))

    def test_invalid_center_stops_without_adjacent_ray_substitution(self):
        model = ClosedLoop()
        run_steps(model, 0, 1, 4)
        model.receive_range(None, 1)
        stopped = model.advance(1)
        self.assertEqual(stopped['mode'], 'invalid_scan')
        self.assertEqual((stopped['cmd_linear_mps'], stopped['cmd_angular_rps']), (0, 0))
        model.receive_range(1, .9)
        self.assertIsNone(model.distance_m)

    def test_rewind_and_future_packet_recover_without_waiting_old_epoch(self):
        model = ClosedLoop()
        run_steps(model, 10, 11, 4)
        self.assertEqual(model.advance(0)['mode'], 'clock_reset')
        self.assertIsNone(model.scan_stamp_s)
        resumed = run_steps(model, .01, .8, 4)
        self.assertEqual(resumed[-1]['mode'], 'forward')
        model.receive_range(1, 100)
        self.assertEqual(model.advance(.8)['mode'], 'invalid_scan')
        self.assertIsNone(model.scan_stamp_s)
        self.assertEqual(run_steps(model, .81, 1.6, 4)[-1]['mode'], 'forward')

    def test_deterministic_observation_replay(self):
        def trial():
            model = ClosedLoop()
            return run_steps(model, 0, 1, 4) + run_steps(model, 1, 2, 1) + run_steps(model, 2, 3, None, scans=False)
        self.assertEqual(trial(), trial())


def acceptance_fixture():
    # Synthetic fixture tests the validator; it is never used by the ROS run.
    p = Parameters()
    rows, odometry = [], []
    x, yaw = 0.0, 0.0
    for tick in range(3000):
        t = tick / 100
        stale = 20 <= t < 22
        turning = 10 <= t < 11
        mode = 'stale_scan' if stale else 'turning' if turning else 'forward'
        linear, angular = (0, 0) if stale else (0, p.turn_rps) if turning else (p.forward_mps, 0)
        x += linear / 100
        yaw += angular / 100
        rows.append({'time_s': t, 'mode': mode, 'distance_m': 1 if turning else 4,
                     'target_rate_hz': 41 if turning else 14,
                     'current_pa': current_for_rate(41 if turning else 14),
                     'event_count': 20 if turning else 7, 'new_spikes_s': [t] if tick % 5 == 0 else [],
                     'cmd_linear_mps': linear, 'cmd_angular_rps': angular,
                     'observed_cmd_linear_mps': linear, 'observed_cmd_angular_rps': angular})
        odometry.append({'time_s': t, 'x_m': x, 'y_m': 0, 'yaw_rad': yaw, 'linear_mps': linear, 'angular_rps': angular})
    return rows, odometry, [{'time_s': 20, 'enabled': False}, {'time_s': 22, 'enabled': True}], asdict(p), {'raw': 600, 'forwarded': 560, 'valid_forward': 560}


class AcceptanceTests(unittest.TestCase):
    def test_requires_real_sensor_frames_and_measured_motion(self):
        args = acceptance_fixture()
        self.assertTrue(assess(*args)['passed'])
        missing_frames = (*args[:4], {})
        self.assertFalse(assess(*missing_frames)['checks']['real_lidar_frames'])
        stopped = deepcopy(args)
        for sample in stopped[1]:
            sample.update(x_m=0, y_m=0, yaw_rad=0, linear_mps=0, angular_rps=0)
        report = assess(*stopped)
        self.assertFalse(report['checks']['measured_motion'])
        self.assertFalse(report['checks']['measured_turn'])
        self.assertFalse(report['checks']['fresh_sensor_recovery'])

    def test_checks_every_stale_row_and_observed_commands(self):
        args = acceptance_fixture()
        args[0][2100].update(mode='forward', cmd_linear_mps=.25, observed_cmd_linear_mps=.25)
        self.assertFalse(assess(*args)['checks']['stale_command_stops'])
        args = acceptance_fixture()
        args[0][500]['observed_cmd_linear_mps'] = 9
        self.assertFalse(assess(*args)['checks']['bounded_commands'])
        args = acceptance_fixture()
        args[0][500]['current_pa'] = 0
        self.assertFalse(assess(*args)['checks']['lab3_formula_matches_logged_input'])
        self.assertFalse(assess(args[0], args[1], [], args[3], args[4])['passed'])


if __name__ == '__main__':
    unittest.main()
