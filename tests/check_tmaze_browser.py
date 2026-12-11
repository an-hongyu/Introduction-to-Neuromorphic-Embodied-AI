"""Check T-maze configuration resets and saved records through the actual UI."""
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = "/Introduction-to-Neuromorphic-Embodied-AI"


class SourceSite(SimpleHTTPRequestHandler):
    """Serve the published directory shape without building the whole book."""

    def translate_path(self, path):
        route = urlsplit(path).path
        if route.startswith(BASE + "/"):
            route = route[len(BASE):]
        if route in ("/experiment-build.js", "/experiment-export.js"):
            return str(ROOT / "assets" / route.lstrip("/"))
        return super().translate_path(route)

    def log_message(self, *_args):
        pass


def assert_fresh(page, count, mode):
    state = page.evaluate("BrainXLab.getState()")
    assert state["status"] == "paused"
    assert state["time"] == state["spatial"]["time_s"] == 0
    assert state["path"] == state["rewards"] == state["totalSpikes"] == 0
    assert state["spatial"]["total_spikes"] == 0
    assert len(state["trajectory"]) == 1
    assert state["trajectory"][0][:3] == [0, 0, 0]
    assert state["spikes"] == state["spatial"]["spikes"] == []
    assert state["spatial"]["maps"] == []
    assert state["spatial"]["config"]["n_grid"] == count
    assert state["spatial"]["place_mode"] == mode
    assert len(state["spatial"]["counts"]) == count + 18
    expect(page.locator("#runLabel")).to_have_text("Start exploration")
    return state


server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SourceSite, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("BORDER_TEST_CHROMIUM"))
        page = browser.new_page(viewport={"width": 1280, "height": 960}, accept_downloads=True)
        errors, failed_resources = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda response: failed_resources.append(response.url)
                if response.status >= 400 and urlsplit(response.url).path not in ("/api/state", "/favicon.ico") else None)
        page.goto(f"http://127.0.0.1:{server.server_port}{BASE}/simulator/tmaze/")
        page.wait_for_function("window.BrainXLab && window.NEAIExperimentExport && window.BrainXExperiment")
        expect(page.locator("#exportButton")).to_have_text("↓ Save experiment")
        assert_fresh(page, 12, "reference")

        page.locator("#seedInput").fill("23")
        page.locator("#seedInput").press("Tab")
        page.locator("#durationInput").select_option("120")
        page.locator("#gridCount").select_option("24")
        state = assert_fresh(page, 24, "pattern")
        assert state["seed"] == 23 and state["duration"] == 120
        expect(page.locator("#populationSummary")).to_have_text("36 LIDAR · 42 SPATIAL")
        expect(page.locator("#mappingTitle")).to_contain_text("18 × 24")
        expect(page.locator("#mappingInfo")).to_contain_text("Full 24-grid template")
        assert page.locator('#placeSource option[value="mapped"]').evaluate("option => option.disabled")

        page.locator("#runButton").click()
        page.wait_for_function("BrainXLab.getState().time >= .2")
        # Changing population while running must stop and reset both clocks.
        page.locator("#gridCount").select_option("36")
        state = assert_fresh(page, 36, "pattern")
        assert state["session"]["reset_history"][-1]["previous_session"]["time_s"] > 0
        expect(page.locator("#mappingTitle")).to_contain_text("18 × 36")
        expect(page.locator("#mappingDescription")).to_contain_text("all 36 grid inputs")

        # Returning to 12 preserves a compatible choice and enables all modes.
        page.locator("#gridCount").select_option("12")
        assert_fresh(page, 12, "pattern")
        for mode in ("mapped", "coincidence", "reference"):
            page.locator("#runButton").click()
            page.wait_for_function("BrainXLab.getState().time >= .1")
            page.locator("#placeSource").select_option(mode)
            state = assert_fresh(page, 12, mode)
            assert state["session"]["reset_history"][-1]["reason"] == "place_source_changed"

        page.locator("#gridCount").select_option("36")
        page.locator("#spatialMapMode").select_option("observed")
        page.locator("#runButton").click()
        page.wait_for_function("BrainXLab.getState().time >= .3")
        page.locator("#runButton").click()
        paused = page.evaluate("BrainXLab.getState()")
        assert paused["status"] == "paused" and paused["totalSpikes"] > 0
        with page.expect_download() as download_info:
            page.locator("#exportButton").click()
        download = download_info.value
        assert download.suggested_filename.startswith("brainx-browser-seed-23-")
        record = json.loads(Path(download.path()).read_text())
        assert record["schema"] == "neai.experiment.v1"
        assert record["model"]["grid_neurons"] == record["configuration"]["model"]["grid_neurons"] == 36
        assert record["configuration"]["spatial"]["n_grid"] == 36
        assert record["configuration"]["view"]["map_view"] == "observed"
        assert record["configuration"]["seed"] == 23
        assert record["state"]["time_s"] == record["state"]["spatial_time_s"] == paused["time"]
        assert len(record["results"]["spatial"]["counts"]) == 54
        assert record["results"]["trajectory"] == record["trajectory"]
        assert record["provenance"]["source_commit"] == page.evaluate("NEAI_BUILD.source_commit")
        assert record["provenance"]["reset_history"][-1]["reason"] == "grid_population_changed"
        assert record["protocol"]["raster_window_s"] == 4
        assert any("most recent 4" in text for text in record["limitations"])

        page.locator("#resetButton").click()
        state = assert_fresh(page, 36, "pattern")
        assert state["seed"] == 23 and state["duration"] == 120
        assert state["session"]["reset_history"][-1]["reason"] == "manual_reset"
        assert not errors, errors
        assert not failed_resources, failed_resources
        output = ROOT / "_build" / "exercise-qa"
        output.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(output / "tmaze-save-desktop.png"), full_page=True)
        browser.close()
finally:
    server.shutdown()
    server.server_close()

print("T-maze UI passed active labels, population/mode resets, shared save download, source paths, and preserved seed/duration.")
