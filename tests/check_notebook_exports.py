"""Check portable helpers and the numerical records from executed numbered labs.

Run after tests/execute_notebook.py. Checks use each record's own parameters and
observations, not a fixed realization of a stochastic experiment.
"""
import datetime
import json
import math
from pathlib import Path
import re

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
CASES = {
    "lab-1-lif": "lif_neuron.ipynb",
    "lab-2-visual": "visual_perception.ipynb",
    "lab-4-vibration": "vibration_encoding.ipynb",
    "lab-5-hebbian": "hebbian_learning.ipynb",
    "lab-6-place": "place_cells.ipynb",
    "lab-7-grid-place": "grid_to_place.ipynb",
    "lab-8-head-direction": "head_direction_cells.ipynb",
    "lab-9-border": "border_cells.ipynb",
    "lab-10-speed": "speed_cells.ipynb",
}


def reject_nonfinite(token):
    raise AssertionError(f"Nonstandard JSON numeric token: {token}")


def finite_tree(value):
    if isinstance(value, dict):
        for item in value.values():
            finite_tree(item)
    elif isinstance(value, list):
        for item in value:
            finite_tree(item)
    elif isinstance(value, float):
        assert math.isfinite(value)


def array(values):
    # Null rate/RMS entries are deliberately unavailable, never measured zeros.
    return np.asarray(values, dtype=float)


def same(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=1e-9, atol=1e-9, equal_nan=True)


def counts(values):
    value = array(values)
    assert np.all(value >= 0) and np.all(value == np.floor(value))
    return value


def rates_from_counts(spikes, occupancy, rates, minimum=0):
    occupancy, spikes, rates = array(occupancy), array(spikes), array(rates)
    assert occupancy.shape == spikes.shape == rates.shape
    assert np.all(occupancy >= 0)
    eligible = (occupancy > 0) & (occupancy >= minimum)
    expected = np.full(occupancy.shape, np.nan)
    np.divide(spikes, occupancy, out=expected, where=eligible)
    same(rates, expected)


def event_window(events, time):
    events, time = array(events), array(time)
    assert time.size and np.all(np.diff(time) > 0)
    assert np.all(np.diff(events) >= 0)
    assert np.all(events >= 0) and np.all(events <= time[-1] + 1e-9)


def check_lif(c, r):
    time, voltage, current = map(array, (r["time_ms"], r["voltage_mV"], r["input_current_pA"]))
    assert time.shape == voltage.shape and time.size == current.size + 1
    same(np.diff(time), c["parameters"]["dt_ms"])
    same(time[-1], c["duration_ms"])
    same(current, c["current_pA"])
    event_window(r["spike_times_ms"], time)
    spikes = array(r["spike_times_ms"])
    if spikes.size > 1:
        same(r["interval_rate_Hz"], 1000 / np.diff(spikes).mean())
    else:
        assert r["interval_rate_Hz"] is None
    assert np.all(voltage < c["parameters"]["threshold_mv"])


def check_visual(c, r):
    for color in r["colors"].values():
        same(array(color["rgb_normalized"]), array(color["rgb8"]) / 255)
        assert len(color["rates_Hz"]) == len(c["preferred_hues_deg"])
        for rate, events in zip(color["rates_Hz"], color["schematic_spike_times_ms"]):
            assert len(events) == math.floor(rate * c["raster_window_s"])
            event_window(events, [0, c["raster_window_s"] * 1000])
        if color["saturation"] == 0:
            assert color["hue_deg"] is None and color["hue_distances_deg"] is None
            same(color["rates_Hz"], 0)
    extension = r["red_excess_extension"]
    assert len(extension["normalized_rgb_patches"]) == len(extension["features"]) == len(extension["spike_counts"])
    counts(extension["spike_counts"])


def check_vibration(c, r):
    times, rms, current = map(array, (r["imu_time_s"], r["rms_m_s2"], r["input_current_pA"]))
    assert times.size == len(r["acceleration_m_s2"]) == len(r["cue_active"]) == rms.size == current.size
    same(np.diff(times), 1 / c["imu_Hz"])
    same(times[-1], c["duration_s"])
    assert all(value is None for value in r["rms_m_s2"][:c["calibration_samples"]])
    same(current, c["gain_pA_per_m_s2"] * np.nan_to_num(rms, nan=0))
    assert np.array_equal(r["cue_active"], rms >= c["cue_threshold_m_s2"])
    lif_time, voltage = map(array, (r["lif_time_s"], r["voltage_V"]))
    assert lif_time.shape == voltage.shape
    same(np.diff(lif_time), c["lif"]["dt_s"])
    same(lif_time[-1], times[-1])
    same(voltage[0], c["lif"]["rest_V"])
    assert np.all(voltage < c["lif"]["threshold_V"])
    event_window(r["spike_times_s"], lif_time)


def check_hebbian(c, r):
    for name, history in r["training_weight_histories"].items():
        assert len(history) == c["conditioning_trials"] + 1
        probe = r["frozen_probes"][name]
        assert len(probe["time_ms"]) == len(probe["voltage_mV"])
        event_window(probe["spike_times_ms"], probe["time_ms"])
        same(probe["current_pA"], 50 + 200 * history[-1])
        assert probe["ideal_reverse_distance_magnitude_m"] >= 0
    weights = array(r["association_weights"])
    assert weights.shape == (len(c["paired_outputs"][0]), len(c["patterns"][0]))
    same(r["recall_scores"], array(c["cues"]) @ weights.T)
    delta, change = map(array, (r["stdp_delta_t_ms"], r["stdp_delta_w"]))
    assert delta.shape == change.shape
    assert np.all(change[delta > 0] > 0) and np.all(change[delta < 0] < 0)
    same(change[delta == 0], 0)


def check_spatial(c, r, place):
    position, spikes = array(r["position_xy_m"]), counts(r["spike_counts"])
    time = array(r["time_s" if place else "interval_start_s"])
    assert position.shape == (spikes.size, 2) and time.size == spikes.size
    same(np.diff(time), c["dt_s"])
    edges = array(r["bin_edges_m"])
    occupancy = np.histogram2d(*position.T, bins=(edges, edges))[0] * c["dt_s"]
    histogram = np.histogram2d(*position.T, bins=(edges, edges), weights=spikes)[0]
    same(r["occupancy_s"], occupancy)
    same(r["spike_map"], histogram)
    same(occupancy.sum(), spikes.size * c["dt_s"])
    same(histogram.sum(), spikes.sum())
    rates_from_counts(histogram, occupancy, r["rate_map_Hz"], c.get("minimum_occupancy_s", 0))
    if place:
        same(r["measured_total_spikes"], spikes.sum())
        same(r["expected_total_spikes"], array(r["expected_rate_Hz"]).sum() * c["dt_s"])
        rates, reference = array(r["rate_map_Hz"]), array(r["reference_rate_Hz"])
        if np.isfinite(rates).any():
            same(r["sampled_bin_MAE_Hz"], np.nanmean(np.abs(rates - reference)))
        else:
            assert r["sampled_bin_MAE_Hz"] is None
    else:
        assert len(r["nearest_range_m"]) == len(r["input_current_A"]) == spikes.size
        distances, distance_edges = array(r["nearest_range_m"]), array(r["distance_bin_edges_m"])
        exposure = np.histogram(distances, bins=distance_edges)[0] * c["dt_s"]
        distance_counts = np.histogram(distances, bins=distance_edges, weights=spikes)[0]
        same(r["distance_exposure_s"], exposure)
        rates_from_counts(distance_counts, exposure, r["distance_rate_Hz"], 0.5)


def check_grid(c, r):
    x, y, rates, drive, place = map(array, (r["x_m"], r["y_m"], r["input_rates_Hz"], r["normalized_drive"], r["place_rate_Hz"]))
    assert x.shape == y.shape == drive.shape == place.shape
    assert rates.shape == (*x.shape, len(c["cells"]))
    assert np.all(rates >= 0) and np.all(place >= 0)
    same(place, c["place_peak_Hz"] * np.maximum(0, (drive - c["threshold"]) / (1 - c["threshold"])))


def check_heading(c, r):
    time, yaw, raster = map(array, (r["ring_time_s"], r["yaw_rad"], r["ring_raster"]))
    assert yaw.shape == (3, time.size)
    same(np.diff(time), c["ring"]["dt_s"])
    if raster.size:
        assert raster.shape[1] == 3
        assert np.all((raster[:, 0] >= 0) & (raster[:, 0] <= time[-1]))
        assert np.all(np.isin(raster[:, 1], [0, 1, 2]))
        assert np.all((raster[:, 2] >= 0) & (raster[:, 2] < 36))
    headings, edges = map(array, (r["sampled_headings_rad"], r["heading_bin_edges_rad"]))
    spikes = counts(r["sampled_spike_counts"])
    assert headings.size == spikes.size == c["tuning"]["samples"]
    occupancy = np.histogram(headings, bins=edges)[0] * c["tuning"]["dt_s"]
    histogram = np.histogram(headings, bins=edges, weights=spikes)[0]
    same(r["occupancy_s"], occupancy)
    same(r["spike_histogram"], histogram)
    same(occupancy.sum(), headings.size * c["tuning"]["dt_s"])
    same(histogram.sum(), spikes.sum())
    rates_from_counts(histogram, occupancy, r["tuning_rate_Hz"], c["tuning"]["minimum_exposure_s"])


def check_speed(c, r):
    assert set(r["trials"]) == set(r["tuning_by_schedule"]) == {"Balanced", "Confounded"}
    edges = array(c["speed_bin_edges_m_s"])
    for schedule, trial in r["trials"].items():
        position, speed = array(trial["position_xy_m"]), array(trial["measured_speed_m_s"])
        assert position.shape == (speed.size + 1, 2)
        assert len(trial["yaw_deg"]) == speed.size
        same(np.linalg.norm(np.diff(position, axis=0), axis=1) / c["dt_s"], speed)
        occupancy = np.histogram(speed, bins=edges)[0] * c["dt_s"]
        same(occupancy.sum(), speed.size * c["dt_s"])
        for column, field in enumerate(["speed_counts", "direction_only_counts"]):
            spikes = counts(trial[field])
            assert spikes.size == speed.size
            histogram = np.histogram(speed, bins=edges, weights=spikes)[0]
            same(histogram.sum(), spikes.sum())
            rates_from_counts(histogram, occupancy, r["tuning_by_schedule"][schedule][column])


helper = (ROOT / "tools/notebook_experiment_export.py").read_text().strip()
for experiment_id, filename in CASES.items():
    notebook = json.loads((NOTEBOOKS / filename).read_text())
    copies = ["".join(cell.get("source", [])) for cell in notebook["cells"]
              if cell["cell_type"] == "code" and "def save_experiment(" in "".join(cell.get("source", []))]
    assert len(copies) == 1 and copies[0].strip() == helper, f"Helper drift: {filename}"
lab3 = json.loads((NOTEBOOKS / "lidar_encoding.ipynb").read_text())
assert not any(cell["cell_type"] == "code" for cell in lab3["cells"]), "Lab 3 must remain Markdown-only"
print("PASS portable helpers match canonical source; Lab 3 remains Markdown-only")

checks = [check_lif, check_visual, check_vibration, check_hebbian,
          lambda c, r: check_spatial(c, r, True), check_grid, check_heading,
          lambda c, r: check_spatial(c, r, False), check_speed]
for (experiment_id, filename), check in zip(CASES.items(), checks):
    path = NOTEBOOKS / "experiment-results" / f"{experiment_id}.json"
    assert path.is_file(), f"Execute notebooks before checking exports: missing {path}"
    record = json.loads(path.read_text(), parse_constant=reject_nonfinite)
    finite_tree(record)
    assert record["schema"] == "neai.experiment.v1"
    assert record["experiment"]["id"] == experiment_id
    assert record["experiment"]["title"] and record["experiment"]["kind"] == "notebook-teaching-model"
    assert datetime.datetime.fromisoformat(record["exported_at"].replace("Z", "+00:00")).tzinfo is not None
    assert record["provenance"]["notebook"] == f"notebooks/{filename}"
    commit = record["provenance"]["source_commit"]
    assert commit is None or re.fullmatch(r"[0-9a-fA-F]{40}", commit)
    assert record["provenance"]["source_dirty"] is None or isinstance(record["provenance"]["source_dirty"], bool)
    assert record["provenance"]["software_versions"]["python"]
    assert record["configuration"] and record["protocol"]["scope"] and record["limitations"]
    check(record["configuration"], record["results"])
    print(f"PASS {experiment_id}: valid JSON, timing, units and result consistency")
