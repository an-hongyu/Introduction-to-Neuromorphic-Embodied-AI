"""Exercise the three-trial Bjerknes lab in Chromium."""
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
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("BORDER_TEST_CHROMIUM"))
        page = browser.new_page(viewport={"width": 900, "height": 980})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{server.server_port}/border-bjerknes-interactive.html")
        expect(page.locator("#error")).to_have_text("0.49 Hz")
        expect(page.locator("#time")).to_have_attribute("max", "45049")
        expect(page.locator("#readout")).to_contain_text("130 simulated spikes")
        assert page.evaluate("BjerknesData.trials.map(t => t.spikeUs.length)") == [177, 197, 153]
        # Glancing LiDAR rays far north of the barrier tip cannot excite its field.
        assert page.evaluate("BjerknesModel.scan(32, 60, 0, true, 'aligned')") > 30
        assert abs(page.evaluate("BjerknesModel.scan(32, 12, 0, true, 'aligned')") - 2) < 1e-6
        def image(name):
            return page.locator(f"#{name}").evaluate("(canvas) => canvas.toDataURL()")

        rat_plots = [image("rat-track"), image("rat-map")]
        full_robot = [image("robot-track"), image("robot-map")]
        page.locator("#speed").select_option("60")
        page.get_by_role("button", name="Play replay").click()
        page.wait_for_function("Number(document.querySelector('#time').value) > 50")
        page.get_by_role("button", name="Reset robot").click()
        expect(page.locator("#time")).to_have_value("0")
        expect(page.locator("#readout")).to_contain_text("0 simulated spikes")
        expect(page.locator("#error")).to_have_text("—")
        assert [image("rat-track"), image("rat-map")] == rat_plots
        empty_robot = [image("robot-track"), image("robot-map")]
        assert empty_robot != full_robot
        # The first trial has no barrier. The path interior and every map bin are clear.
        assert page.locator("#robot-track").evaluate("""canvas => {
            const size = canvas.width;
            const pixels = canvas.getContext("2d")
                .getImageData(size * .12, size * .075, size * .80, size * .78).data;
            return pixels.every((value, i) => value === pixels[i % 4]);
        }""")
        assert page.locator("#robot-map").evaluate("""canvas => {
            const ctx = canvas.getContext("2d");
            const scale = canvas.width / 360;
            const side = BjerknesModel.SIDE;
            const tile = 306 * scale / side;
            for (let row = 0; row < side; row++) {
                for (let col = 0; col < side; col++) {
                    const pixel = ctx.getImageData(32 * scale + (col + .5) * tile,
                                                   16 * scale + (row + .5) * tile, 1, 1).data;
                    if (pixel.join() !== "228,235,239,255") return false;
                }
            }
            return true;
        }""")
        page.get_by_role("button", name="Play replay").click()
        page.wait_for_function("Number(document.querySelector('#time').value) > 500")
        page.get_by_role("button", name="Pause replay").click()
        expect(page.locator("#robot-map-title")).to_contain_text("replay so far")
        assert image("robot-track") not in (empty_robot[0], full_robot[0])
        assert image("rat-map") == rat_plots[1]
        page.locator("#time").evaluate("""input => {
            input.value = 22500;
            input.dispatchEvent(new Event("input"));
        }""")
        assert image("robot-map") not in (empty_robot[1], full_robot[1])
        expect(page.locator("#readout")).to_contain_text("simulated spikes so far")
        page.locator("#time").press("End")
        expect(page.locator("#error")).to_have_text("0.49 Hz")
        assert image("robot-map") == full_robot[1]
        page.get_by_role("button", name="Reset robot").click()
        assert [image("robot-track"), image("robot-map")] == empty_robot
        page.locator("#width").press("End")
        expect(page.locator("#width-value")).to_have_text("20 cm")
        page.locator("#fit").click()
        expect(page.locator("#width")).to_have_value("6")
        expect(page.locator("#gain")).to_have_value("38")
        page.locator("#lock").check()
        page.locator("#trial").select_option("2")
        expect(page.locator("#error")).to_have_text("0.41 Hz")
        expect(page.locator("#width")).to_be_disabled()
        expect(page.locator("#gain")).to_have_value("38")
        page.locator("#trial").select_option("1")
        expect(page.locator("#error")).to_have_text("0.66 Hz")
        strip = page.get_by_role("row", name="Left of inserted barrier")
        expect(strip).to_contain_text("0.60")
        expect(strip).to_contain_text("1.96")
        map_image = page.locator("#robot-map").evaluate("(canvas) => canvas.toDataURL()")
        page.locator("#surfaces").select_option("outer")
        expect(strip).to_contain_text("0.00")
        expect(page.locator("#error")).to_have_text("0.56 Hz")
        assert map_image != page.locator("#robot-map").evaluate("(canvas) => canvas.toDataURL()")
        page.locator("#surfaces").select_option("aligned")
        page.locator("#motion").select_option("drive")
        expect(page.locator("#error-panel")).to_be_hidden()
        page.locator("#target-x").fill("34")
        page.get_by_role("button", name="Navigate", exact=True).click()
        expect(page.locator("#readout")).to_contain_text("Target overlaps barrier")
        page.locator("#target-x").fill("65")
        page.get_by_role("button", name="Navigate", exact=True).click()
        expect(page.locator("#readout")).to_contain_text("Target reached", timeout=12000)
        assert page.evaluate("""
          BjerknesModel.route({x: 12, y: 12}, {x: 65, y: 12}, true)
            .filter(point => point.y > BjerknesModel.WALL.top).length === 2
        """)
        page.locator("#motion").select_option("replay")
        expect(page.locator("#error")).to_have_text("0.66 Hz")
        page.set_viewport_size({"width": 320, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        assert not errors, errors
        browser.close()
finally:
    server.shutdown()
    server.server_close()

print("Bjerknes robot lab passed replay, calibration, held-out transfer, navigation, and mobile checks.")
