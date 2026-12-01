"""Scientific contract tests for Lab 11's NumPy companion.

Run with: python -m unittest discover -s tests -p test_surface_calibration_python.py
The optional Node checks replay exactly the same sensors through both engines;
no equality of their independent noisy RNG streams is asserted.
"""

import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import shutil
import subprocess
import unittest

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("surface_calibration", ROOT / "simulator" / "surface_calibration.py")
LAB = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LAB)


def packet(i, context="floor", confidence=1.0, measured_range=None, u=.6):
    return {"dt": .05, "u": u, "range": measured_range,
            "appearance": {"context": context, "confidence": confidence}}


def node_json(source, payload):
    process = subprocess.run([shutil.which("node"), "-e", source], input=json.dumps(payload),
                             text=True, capture_output=True, cwd=ROOT, check=True)
    return json.loads(process.stdout)


class TestSurfaceCalibration(unittest.TestCase):
    def test_actual_photo_frontend_and_speed_rate_contract(self):
        self.assertEqual(hashlib.sha256(LAB.CARPET_RGB.tobytes()).hexdigest(),
                         "4332ddd9e338c007b812283b701c0c185e506f6b2258250237ea101b2115ee35")
        self.assertEqual(LAB.extract_appearance(LAB.sample_camera(2))["context"], "floor")
        self.assertEqual(LAB.extract_appearance(LAB.sample_camera(5))["context"], "carpet")
        self.assertEqual(LAB.extract_appearance(LAB.sample_camera(4))["context"], "unknown")
        # Uniform red is not accepted as the photographed textured carpet.
        uniform_red = np.broadcast_to([160, 90, 68], (8, 8, 3))
        self.assertEqual(LAB.extract_appearance(uniform_red)["context"], "unknown")
        speeds = np.array([-.1, 0, .2, .6, 1.4])
        rates = LAB.speed_encode(speeds)
        self.assertEqual(rates.shape, (5, 12))
        self.assertTrue(np.all(rates >= 0))
        np.testing.assert_allclose(LAB.speed_decode(rates), np.maximum(speeds, 0), atol=1e-14)

    def test_no_reference_means_no_gain_learning_or_truth_access(self):
        a = LAB.SurfaceEKF({"floorGain": .2, "carpetGain": .3})
        b = LAB.SurfaceEKF({"floorGain": 1.5, "carpetGain": 1.4})
        prior = copy.deepcopy(a.export_memory())
        for i in range(150):
            context = "floor" if i < 50 else "unknown" if i < 65 else "carpet"
            p = packet(i, context, measured_range=None)
            truth_poisoned = dict(p, truthX=100000 + i, trueGain=-999, trueSurface="not-a-sensor")
            out_a, out_b = a.step(p), b.step(truth_poisoned)
            np.testing.assert_allclose(out_a["covariance"], out_b["covariance"], rtol=0, atol=0)
            self.assertEqual(out_a["gains"], out_b["gains"])
            self.assertFalse(out_a["gainUpdated"])
        self.assertEqual(a.export_memory(), prior)
        self.assertGreater(a.P[0, 0], 0)

    def test_unknown_freezes_gains_and_new_reference_reanchors_only_pose(self):
        ekf = LAB.SurfaceEKF()
        for i in range(1, 31):
            ekf.step(packet(i, measured_range=11 - .9 * .6 * .05 * i if i % 5 == 0 else None))
        memory = copy.deepcopy(ekf.export_memory())
        self.assertGreater(abs(ekf.P[0, 1]), 0)
        # Existing x-g covariance must not let an unknown-surface residual train gains.
        for i in range(4):
            out = ekf.step(packet(i, "unknown", measured_range=9.5))
            self.assertFalse(out["gainUpdated"])
            self.assertEqual(ekf.export_memory(), memory)
        for i in range(3):
            out = ekf.step(packet(i, "carpet", measured_range=9.4 if i == 2 else None))
        self.assertEqual(out["update"], "reference-anchor")
        self.assertEqual(ekf.export_memory(), memory)
        np.testing.assert_array_equal(ekf.P[0, 1:], [0, 0])
        self.assertAlmostEqual(ekf.P[0, 0], LAB.DEFAULTS["lidarSigma"] ** 2)
        self.assertAlmostEqual(ekf.state[0], 1.6)

    def test_current_reference_cannot_retroactively_change_encoded_speed(self):
        a, b = LAB.SurfaceEKF(), LAB.SurfaceEKF()
        for i in range(1, 41):
            p = packet(i, measured_range=11 - .6 * .05 * i if i % 5 == 0 else None)
            a.step(p)
            b.step(p)
        ra = a.step(packet(41, measured_range=9.75))
        rb = b.step(packet(41, measured_range=9.85))
        self.assertEqual(ra["predictiveSpeed"], rb["predictiveSpeed"])
        self.assertEqual(ra["rates"], rb["rates"])
        self.assertEqual(ra["speedDistance"], rb["speedDistance"])
        self.assertNotEqual(ra["distance"], rb["distance"])

    def test_full_memory_covariance_survives_independent_fixture_reset(self):
        memory = {"gains": [1.03, .72], "covariance": [[.03, .007], [.007, .04]]}
        ekf = LAB.SurfaceEKF(memory=memory)
        for i in range(20):
            ekf.step(packet(i))
        self.assertGreater(abs(ekf.P[0, 1]), 0)
        ekf.reset_pose()
        self.assertEqual(ekf.export_memory(), memory)
        self.assertEqual(ekf.state[0], 0)
        self.assertEqual(ekf.speed_distance, 0)
        np.testing.assert_array_equal(ekf.P[0], [0, 0, 0])
        with self.assertRaises(ValueError):
            LAB.SurfaceEKF(memory={"gains": [1, 1], "covariance": [[1, 2], [2, 1]]})
        with self.assertRaises(ValueError):
            ekf.step({"dt": float("inf"), "u": .5})

    def test_recall_memory_improves_distance_without_any_reference(self):
        experiment = LAB.run_experiment()
        train, recall = experiment["trials"]["learning"], experiment["trials"]["recall"]
        self.assertGreater(train["metrics"]["gainUpdates"], 0)
        self.assertEqual(recall["metrics"]["referencesDelivered"], 0)
        self.assertEqual(recall["metrics"]["gainUpdates"], 0)
        self.assertEqual(train["endMemory"], recall["endMemory"])
        self.assertEqual(recall["resetMemory"], LAB.fresh_memory())
        self.assertLess(recall["metrics"]["retained"]["speedDistanceRMSE"],
                        .4 * recall["metrics"]["reset"]["speedDistanceRMSE"])
        np.testing.assert_allclose(recall["cellDistance"],
                                   np.cumsum(LAB.speed_decode(recall["speedRates"])) * LAB.DEFAULTS["dt"],
                                   atol=2e-13)
        # Independent physical stopping fixture is recorded and never supplied as calibration.
        self.assertEqual(recall["metrics"]["endpointGuard"], 1)
        self.assertFalse(train["referenceAvailable"][-1])
        self.assertFalse(recall["referenceAvailable"][-1])
        for trial in (train, recall):
            self.assertTrue(np.all(np.isfinite(trial["cellDistance"])))
            eig = np.linalg.eigvalsh(trial["covariance"])
            self.assertGreaterEqual(float(eig.min()), -1e-10)

    @unittest.skipUnless(shutil.which("node"), "Node unavailable for cross-language replay")
    def test_fixed_sensor_replay_matches_browser_filter(self):
        fixture = []
        true_distance = 0.0
        for i in range(160):
            context = "floor" if i < 40 else "unknown" if i < 48 else "carpet" if i < 115 else "floor"
            wheel = .45 + .03 * math.sin(i / 7)
            true_distance += wheel * (.7 if context == "carpet" else 1) * .05
            measured_range = 11 - true_distance + .003 * math.cos(i) if (i + 1) % 5 == 0 else None
            fixture.append(packet(i, context, measured_range=measured_range, u=wheel + .005 * math.sin(2 * i)))
        memory = {"gains": [1.02, .95], "covariance": [[.04, .008], [.008, .05]]}
        py_filter = LAB.SurfaceEKF(memory=memory)
        py_rows = [py_filter.step(p) for p in fixture]
        js_rows = node_json("""
          const fs=require('fs');
          const data=JSON.parse(fs.readFileSync(0,'utf8'));
          const lab=require('./assets/surface-calibration-model.js');
          const filter=lab.createEstimator({},data.memory);
          process.stdout.write(JSON.stringify(data.packets.map(p=>filter.step(p))));
        """, {"memory": memory, "packets": fixture})
        for a, b in zip(py_rows, js_rows):
            for key in ("distance", "gains", "covariance", "speedDistance", "rates", "predictiveSpeed", "decodedSpeed"):
                np.testing.assert_allclose(a[key], b[key], rtol=2e-12, atol=2e-13, err_msg=key)
            self.assertEqual(a["update"], b["update"])
            self.assertEqual(a["calibrationSpanPure"], b["calibrationSpanPure"])

    @unittest.skipUnless(shutil.which("node"), "Node unavailable for noiseless experiment parity")
    def test_noiseless_experiment_matches_browser_physics_and_camera(self):
        config = {"odoSigma": 0, "slipSigma": 0, "lidarSigma": 0}
        py = LAB.run_experiment(config)
        js = node_json("""
          const fs=require('fs');
          const config=JSON.parse(fs.readFileSync(0,'utf8'));
          const lab=require('./assets/surface-calibration-model.js');
          const result=lab.simulate(config);
          const out={};
          for(const name of ['learning','recall']) out[name]=result.trials[name].samples.map(r=>({
            t:r.t,trueX:r.xTrue,odoSpeed:r.u,context:r.appearance.context,
            cellDistance:r.retained.speedDistance,ekfDistance:r.retained.distance,
            gainFloor:r.retained.gains[0],gainCarpet:r.retained.gains[1],
            referenceAvailable:r.range!==null
          }));
          process.stdout.write(JSON.stringify(out));
        """, config)
        for name in ("learning", "recall"):
            a, b = py["trials"][name], js[name]
            self.assertEqual(len(a["t"]), len(b))
            for key in ("t", "trueX", "odoSpeed", "cellDistance", "ekfDistance", "gainFloor", "gainCarpet"):
                np.testing.assert_allclose(a[key], [row[key] for row in b], rtol=1e-10, atol=2e-11, err_msg=key)
            self.assertEqual(a["context"].tolist(), [row["context"] for row in b])
            self.assertEqual(a["referenceAvailable"].tolist(), [row["referenceAvailable"] for row in b])


if __name__ == "__main__":
    unittest.main()
