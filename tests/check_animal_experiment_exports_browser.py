"""Smoke-test current-run JSON snapshots and downloads in all five animal labs."""
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT / "assets")))
Thread(target=server.serve_forever, daemon=True).start()
CASES = [
    ("place-calibration.html", "trial", "lock", "gain", "replay-reset", "drive"),
    ("grid-calibration.html", "trial", "lock", "gain", "replay-reset", "drive"),
    ("hd-calibration.html", "trial", "lock", "gain", "replay-reset", "turn"),
    ("border-bjerknes-interactive.html", "trial", "lock", "gain", "restart", "drive"),
    ("speed-calibration.html", "replay-block", "replay-lock", "gain", "replay-reset", None),
]
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("BORDER_TEST_CHROMIUM"))
        for filename, selector, lock, gain, reset, independent in CASES:
            page = browser.new_page(accept_downloads=True)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"http://127.0.0.1:{server.server_port}/{filename}")
            page.wait_for_function("Boolean(globalThis.NEAIAnimalExperiment)")
            page.evaluate("NEAI_BUILD.source_commit = '1234567890123456789012345678901234567890'")
            initial = page.evaluate("NEAIAnimalExperiment.snapshot().state.interaction_history")
            assert initial["validation_exposed"] == filename.startswith("speed"), filename
            page.locator(f"#{selector}").select_option("1")
            page.locator(f"#{lock}").check()
            locked = page.evaluate("NEAIAnimalExperiment.snapshot().state")
            assert locked["parameters_locked"] and locked["interaction_history"]["validation_exposed"]
            page.locator(f"#{lock}").uncheck()
            # Export immediately after input: deferred model updates must be flushed.
            page.locator(f"#{gain}").evaluate("input => { input.valueAsNumber += Number(input.step) || 1; input.dispatchEvent(new Event('input')); }")
            with page.expect_download() as download:
                page.locator("#save-experiment").click()
            record = json.loads(Path(download.value.path()).read_text())
            assert record["schema"] == "neai.experiment.v1"
            assert record["provenance"]["source_commit"] == "1234567890123456789012345678901234567890"
            assert record["provenance"]["dataset_version"]
            assert record["configuration"]["seed"] is None
            assert record["state"]["selected_recording_index"] == 1
            assert record["state"]["interaction_history"]["parameter_changes_after_validation_exposure"] >= 1
            assert any(a["action"] == "change_parameter:gain" for a in record["state"]["interaction_history"]["actions"])
            assert record["configuration"]["parameters"] == record["state"]["parameters"]
            assert "NaN" not in json.dumps(record) and "Infinity" not in json.dumps(record)
            if filename.startswith("speed"):
                results = record["results"]
                assert results["dynamic_replay"]["comparison_metrics"] is None
                assert len(results["dynamic_replay"]["model"]["spike_times_s"]) > 0
                assert len(results["static_tuning"]["model_steady_state_rates_hz"]) == 10
                displayed = float(page.locator("#validation-error").inner_text().split()[0])
                assert abs(displayed - results["static_tuning"]["validation_rmse_hz"]) < 0.006
                assert page.locator("#csv").count() == 1
            else:
                assert record["results"]["comparison"]["available"]
                assert len(record["results"]["animal"]["spike_times_ms"]) > 0
                assert len(record["results"]["model"]["spike_times_ms"]) > 0
            page.locator(f"#{reset}").click()
            empty = page.evaluate("""() => {
                const r = NEAIAnimalExperiment.snapshot();
                return { state: r.state, result: r.results.dynamic_replay ? r.results.dynamic_replay.displayed :
                    {spikes: r.results.model.spike_times_ms.length, comparison: r.results.comparison.available} };
            }""")
            if filename.startswith("speed"):
                assert empty["result"]["model_spikes_so_far"] == 0
            else:
                assert empty["result"]["spikes"] == 0 and not empty["result"]["comparison"]
            if independent:
                page.locator("#motion").select_option(independent)
                if independent == "turn":
                    page.locator("#hold").click()
                else:
                    page.locator("#drive-controls button[type='submit'], #drive-controls button.primary").first.click()
                page.wait_for_function("NEAIAnimalExperiment.snapshot().state.model_sample_count > 2")
                scope = page.evaluate("""() => {
                    const r = NEAIAnimalExperiment.snapshot();
                    return { scope:r.results.model.scope, count:r.results.model.sample_count, comparison:r.results.comparison.available };
                }""")
                assert scope["count"] > 0 and not scope["comparison"]
                assert "turn" in scope["scope"] or "navigation" in scope["scope"]
            assert not errors, (filename, errors)
            print(filename, "passed download, parameter history, validation exposure and current-scope checks")
            page.close()
        browser.close()
finally:
    server.shutdown()
    server.server_close()
