"""Check synchronized speed replay, fixed validation parameters, and responsive layout."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT / "assets")))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("BORDER_TEST_CHROMIUM"))
        page = browser.new_page(viewport={"width": 1000, "height": 1000})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{server.server_port}/speed-calibration.html")
        page.wait_for_function("window.SpeedReplayLab !== undefined")
        expect(page.locator(".speed-provenance")).to_contain_text("does not classify it as a speed cell")
        assert page.evaluate("SpeedReplayLab.state().ratSpikes") == 1127
        expect(page.locator("#replay-rat-count")).to_have_text("0")
        expect(page.locator("#replay-model-count")).to_have_text("0")

        # Both traces advance on the same clock and scrubbing yields the exact recorded count.
        page.locator("#replay-speed").select_option("60")
        page.locator("#replay-play").click()
        page.wait_for_function("SpeedReplayLab.state().time > 5")
        page.locator("#replay-play").click()
        assert not page.evaluate("SpeedReplayLab.state().playing")
        page.locator("#replay-time").press("End")
        expect(page.locator("#replay-rat-count")).to_have_text("1127")
        assert int(page.locator("#replay-model-count").inner_text()) > 0

        initial_error = float(page.locator("#calibration-error").inner_text().split()[0])
        page.locator("#fit").click()
        fitted_error = float(page.locator("#calibration-error").inner_text().split()[0])
        assert fitted_error <= initial_error
        fitted = page.evaluate("SpeedReplayLab.state().parameters")
        page.locator("#replay-lock").check()
        expect(page.locator("#baseline")).to_be_disabled()
        expect(page.locator("#fit")).to_be_disabled()
        expect(page.locator("#reset")).to_be_disabled()
        page.locator("#replay-block").select_option("1")
        assert page.evaluate("SpeedReplayLab.state().parameters") == fitted
        assert page.evaluate("SpeedReplayLab.state().ratSpikes") == 632
        page.locator("#replay-time").press("End")
        expect(page.locator("#replay-rat-count")).to_have_text("632")
        page.locator("#replay-reset").click()
        expect(page.locator("#replay-rat-count")).to_have_text("0")
        assert page.evaluate("SpeedReplayLab.state().parameters") == fitted

        # A model change must recompute its independent spike train without changing data.
        page.locator("#replay-lock").uncheck()
        previous = page.evaluate("SpeedReplayLab.state()")
        page.locator("#gain").press("Home")
        current = page.evaluate("SpeedReplayLab.state()")
        assert current["modelRevision"] > previous["modelRevision"]
        assert current["ratSpikes"] == previous["ratSpikes"]
        assert current["modelSpikes"] != previous["modelSpikes"]
        page.locator("#reset").click()
        expect(page.locator("#tau")).to_have_value("120")

        page.locator("#replay-time").fill("30")
        output = ROOT / "_build" / "exercise-qa"
        output.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(output / "speed-replay-desktop.png"), full_page=True)
        page.set_viewport_size({"width": 320, "height": 780})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(output / "speed-replay-mobile.png"), full_page=True)
        assert not errors, errors
        browser.close()
finally:
    server.shutdown()
    server.server_close()

print("Speed replay passed playback, exact recorded counts, calibration, locked validation, reset, and mobile checks.")
