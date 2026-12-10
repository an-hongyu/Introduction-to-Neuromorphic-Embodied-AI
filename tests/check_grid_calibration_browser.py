"""Check the two-block rat grid-cell calibration and robot interaction."""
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
        page.goto(f"http://127.0.0.1:{server.server_port}/grid-calibration.html")
        expect(page.locator("#spacing")).to_have_value("57.6")
        expect(page.locator("#angle")).to_have_value("18.3")
        expect(page.locator("#rmse")).to_have_text("1.77 Hz")
        expect(page.locator("#rat-gridness")).to_have_text("1.21")
        assert page.evaluate("GridCalibrationData.trials.map(trial => trial.spikeUs.length)") == [1963, 1893]
        assert page.evaluate("""() => {
          const f = GridCalibrationData.fit;
          const angle = f.angle * Math.PI / 180;
          const peak = GridCalibration.current(f.x, f.y, f);
          return [0, Math.PI / 3, 2 * Math.PI / 3].every(a => Math.abs(
            GridCalibration.current(f.x + f.spacing * Math.cos(angle + a),
                                    f.y + f.spacing * Math.sin(angle + a), f) - peak) < 1e-10);
        }""")

        page.locator("#spacing").press("Home")
        expect(page.locator("#spacing-value")).to_have_text("25 cm")
        expect(page.locator("#rmse")).not_to_have_text("1.77 Hz")
        page.locator("#fit").click()
        expect(page.locator("#rmse")).to_have_text("1.77 Hz")
        page.locator("#lock").check()
        page.locator("#trial").select_option("1")
        expect(page.locator("#spacing")).to_be_disabled()
        expect(page.locator("#spacing")).to_have_value("57.6")
        expect(page.locator("#rmse")).to_have_text("1.92 Hz")
        expect(page.locator("#map-correlation")).to_have_text("0.82")
        expect(page.locator("#rat-gridness")).to_have_text("1.28")
        expect(page.locator("#robot-gridness")).to_have_text("1.44")

        def capture(name):
            return page.locator(f"#{name}").evaluate("canvas => canvas.toDataURL()")

        rat_rate = capture("rat-map")
        page.locator("#map-view").select_option("autocorrelation")
        expect(page.locator("#correlation-scale")).to_be_visible()
        expect(page.locator("#rate-scale")).to_be_hidden()
        expect(page.locator("#rat-map-title")).to_contain_text("Spatial autocorrelation")
        rat_map, robot_map = capture("rat-map"), capture("robot-map")
        assert rat_map != rat_rate
        page.locator("#replay-reset").click()
        expect(page.locator("#readout")).to_contain_text("0 simulated spikes")
        expect(page.locator("#rmse")).to_have_text("—")
        assert capture("rat-map") == rat_map
        assert capture("robot-map") != robot_map
        page.locator("#speed").select_option(label="120×")
        page.locator("#play").click()
        page.wait_for_function("document.querySelector('#time').valueAsNumber > 500")
        page.locator("#play").click()
        expect(page.locator("#robot-map-title")).to_contain_text("replay so far")
        page.locator("#time").press("End")
        expect(page.locator("#rmse")).to_have_text("1.92 Hz")
        assert capture("robot-map") == robot_map

        page.locator("#map-view").select_option("rate")
        page.locator("#motion").select_option("drive")
        expect(page.locator("#metrics")).to_be_hidden()
        page.get_by_role("button", name="Navigate", exact=True).click()
        expect(page.locator("#readout")).to_contain_text("Target reached", timeout=8000)
        expect(page.locator("#readout")).to_contain_text("LiDAR position (20.0, 105.0)")
        assert " · 0 simulated spikes" not in page.locator("#readout").inner_text()
        page.locator("#drive-reset").click()
        expect(page.locator("#readout")).to_contain_text("Choose a target")
        assert capture("rat-map") == rat_rate

        page.set_viewport_size({"width": 320, "height": 780})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        assert not errors, errors
        browser.close()
finally:
    server.shutdown()
    server.server_close()

print("Grid calibration passed lattice periodicity, validation, correlation plots, replay, navigation and mobile checks.")
