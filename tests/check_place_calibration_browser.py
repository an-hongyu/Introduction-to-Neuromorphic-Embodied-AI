"""Validate the two-trial CA1 place field calibration in Chromium."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(
    ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT / "assets"))
)
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("BORDER_TEST_CHROMIUM"))
        page = browser.new_page(viewport={"width": 900, "height": 900})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{server.server_port}/place-calibration.html")
        expect(page.locator("#rmse")).to_have_text("0.83 Hz")
        expect(page.locator("#rat-rate")).to_have_text("9.43")
        expect(page.locator("#robot-rate")).to_have_text("8.22")
        expect(page.locator("#x")).to_have_value("25")
        expect(page.locator("#y")).to_have_value("65")
        assert page.evaluate("PlaceCalibrationData.trials.map(trial => trial.spikeUs.length)") == [1850, 1887]

        page.locator("#x").press("End")
        expect(page.locator("#x-value")).to_have_text("120 cm")
        expect(page.locator("#rmse")).not_to_have_text("0.83 Hz")
        page.locator("#fit").click()
        expect(page.locator("#rmse")).to_have_text("0.83 Hz")
        page.locator("#lock").check()
        page.locator("#trial").select_option("1")
        expect(page.locator("#x")).to_be_disabled()
        expect(page.locator("#gain")).to_have_value("42")
        expect(page.locator("#rmse")).to_have_text("1.28 Hz")
        expect(page.locator("#peak-error")).to_have_text("0.00 cm")
        expect(page.locator("#robot-rate")).to_have_text("8.80")

        def capture(id):
            return page.locator(f"#{id}").evaluate("canvas => canvas.toDataURL()")

        rat_map = capture("rat-map")
        full_robot = capture("robot-map")
        page.locator("#replay-reset").click()
        expect(page.locator("#time")).to_have_value("0")
        expect(page.locator("#readout")).to_contain_text("0 simulated spikes")
        expect(page.locator("#rmse")).to_have_text("—")
        empty_robot = capture("robot-map")
        assert empty_robot != full_robot
        assert capture("rat-map") == rat_map
        page.locator("#speed").select_option(label="120×")
        page.locator("#play").click()
        page.wait_for_function("Number(document.querySelector('#time').value) > 500")
        page.locator("#play").click()
        expect(page.locator("#robot-map-title")).to_contain_text("replay so far")
        expect(page.locator("#rmse")).to_have_text("—")
        page.locator("#time").press("End")
        expect(page.locator("#rmse")).to_have_text("1.28 Hz")
        assert capture("robot-map") == full_robot

        page.locator("#motion").select_option("drive")
        expect(page.locator("#metrics")).to_be_hidden()
        page.get_by_role("button", name="Navigate", exact=True).click()
        expect(page.locator("#readout")).to_contain_text("Target reached", timeout=8000)
        expect(page.locator("#readout")).to_contain_text("LiDAR position (25.0, 65.0)")
        assert " · 0 simulated spikes" not in page.locator("#readout").inner_text()
        page.locator("#drive-reset").click()
        expect(page.locator("#readout")).to_contain_text("Choose a target")
        assert capture("rat-map") == rat_map

        page.set_viewport_size({"width": 320, "height": 780})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        assert not errors, errors
        browser.close()
finally:
    server.shutdown()
    server.server_close()

print("Place calibration lab passed model fitting, validation, robot-only reset, replay, navigation and mobile checks.")
