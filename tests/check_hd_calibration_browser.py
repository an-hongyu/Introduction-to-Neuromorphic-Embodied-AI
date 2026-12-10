"""Validate the rat head-direction calibration and stationary yaw probe."""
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
        page.goto(f"http://127.0.0.1:{server.server_port}/hd-calibration.html")
        expect(page.locator("#rmse")).to_have_text("1.58 Hz")
        expect(page.locator("#angle")).to_have_value("225")
        expect(page.locator("#width")).to_have_value("78")
        expect(page.locator("#rat-heading")).to_have_text("224.72°")
        assert page.evaluate("HdCalibrationData.trials.map(t => t.spikeUs.length)") == [1152, 1256]
        assert page.evaluate("HdCalibration.error(1, 359)") == 2
        assert page.evaluate("""
           Math.abs(HdCalibration.current(1,{angle:359,width:35,gain:25})
                  - HdCalibration.current(357,{angle:359,width:35,gain:25})) < 1e-12
        """)

        page.locator("#angle").press("Home")
        expect(page.locator("#angle-value")).to_have_text("0°")
        expect(page.locator("#rmse")).not_to_have_text("1.58 Hz")
        page.locator("#fit").click()
        expect(page.locator("#rmse")).to_have_text("1.58 Hz")
        page.locator("#lock").check()
        page.locator("#trial").select_option("1")
        expect(page.locator("#angle")).to_be_disabled()
        expect(page.locator("#rmse")).to_have_text("2.18 Hz")
        expect(page.locator("#angle-error")).to_have_text("2.92°")
        expect(page.locator("#rat-peak")).to_have_text("13.12")
        expect(page.locator("#robot-peak")).to_have_text("9.58")

        def capture(id):
            return page.locator(f"#{id}").evaluate("canvas => canvas.toDataURL()")

        rat_plot, full_robot = capture("rat-tuning"), capture("robot-tuning")
        page.locator("#replay-reset").click()
        expect(page.locator("#readout")).to_contain_text("0 simulated spikes")
        expect(page.locator("#rmse")).to_have_text("—")
        assert capture("rat-tuning") == rat_plot
        assert capture("robot-tuning") != full_robot
        page.locator("#speed").select_option(label="60×")
        page.locator("#play").click()
        page.wait_for_function("Number(document.querySelector('#time').value) > 250")
        page.locator("#play").click()
        expect(page.locator("#robot-title")).to_contain_text("replay so far")
        page.locator("#time").press("End")
        expect(page.locator("#rmse")).to_have_text("2.18 Hz")
        assert capture("robot-tuning") == full_robot

        page.locator("#motion").select_option("turn")
        expect(page.locator("#metrics")).to_be_hidden()
        page.locator("#hold").click()
        expect(page.locator("#readout")).to_contain_text("mean")
        assert " · 0 simulated spikes" not in page.locator("#readout").inner_text()
        page.locator("#yaw").evaluate("""input => {
          input.value = 45;
          input.dispatchEvent(new Event("input"));
        }""")
        page.locator("#hold").click()
        expect(page.locator("#readout")).to_contain_text("0.00 Hz mean")
        expect(page.locator("#readout")).to_contain_text("Yaw 45.0°")
        assert capture("rat-tuning") == rat_plot
        page.locator("#sweep").click()
        expect(page.locator("#readout")).to_contain_text("mean", timeout=10000)
        assert " · 0 simulated spikes" not in page.locator("#readout").inner_text()

        page.set_viewport_size({"width": 320, "height": 790})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        assert not errors, errors
        browser.close()
finally:
    server.shutdown()
    server.server_close()

print("Head-direction calibration passed circular fit, validation, replay, reset, stationary probe and mobile checks.")
