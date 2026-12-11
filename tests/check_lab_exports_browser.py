"""Download real browser records and check values after interactive changes."""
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
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT / 'assets')))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('BORDER_TEST_CHROMIUM'))
        page = browser.new_page(viewport={'width': 1000, 'height': 900}, accept_downloads=True)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        for filename, lab in [('lif-interactive', 1), ('lidar-wall-interactive', 3),
                              ('vibration-bumps-interactive', 4), ('fear-conditioning-interactive', 5),
                              ('grid-place-interactive', 7), ('head-direction-interactive', 8),
                              ('border-cells-interactive', 9)]:
            page.goto(f'http://127.0.0.1:{server.server_port}/{filename}.html')
            page.wait_for_function('window.NEAI_LAB_EXPORT !== undefined')
            if lab == 1:
                page.locator('#current').fill('350')
                page.locator('#current').dispatch_event('input')
            elif lab == 3:
                page.locator('#robot-position').fill('2')
                page.locator('#robot-position').dispatch_event('input')
            elif lab == 5:
                page.locator('[data-step="3"]').click()
            elif lab == 9:
                page.locator('#play').click()
                page.wait_for_function('NEAI_LAB_EXPORT.record().state.time_s > 0.2')
                page.locator('#play').click()
            with page.expect_download() as info:
                page.locator('#save-experiment').click()
            record = json.loads(Path(info.value.path()).read_text())
            assert record['schema'] == 'neai.experiment.v1'
            assert record['experiment']['id'].startswith(f'lab-{lab}-')
            assert record['provenance']['source_url'].endswith(filename + '.html')
            assert record['configuration'] and record['results'] and record['limitations']
            if lab == 1:
                assert record['configuration']['parameters']['current'] == 350
                assert len(record['results']['spike_times_ms']) > 10
                assert len(record['results']['voltage_mV']) == len(record['results']['time_ms'])
            elif lab == 3:
                assert record['state']['distance_m'] == 2
                assert abs(record['results']['analytical_rate_Hz'] - 32) < 1e-8
            elif lab == 5:
                assert record['protocol']['selected_step'] == 3
                assert record['results']['reverses']
            elif lab == 9:
                assert sum(record['results']['spike_counts']) == record['results']['total_spikes']
                assert abs(sum(record['results']['occupancy_s']) - record['state']['time_s']) < 1e-8
            page.set_viewport_size({'width': 360, 'height': 780})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), filename
            page.set_viewport_size({'width': 1000, 'height': 900})
            print('PASS current-run download:', filename)
        # Exercise the real book wrapper CSS, where added controls formerly
        # overflowed the fixed mobile LiDAR frame despite standalone fitting.
        base = f'http://127.0.0.1:{server.server_port}'
        for filename, wrapper in [('lidar-wall-interactive', 'lidar-wall-playground'),
                                   ('vibration-bumps-interactive', 'vibration-bumps-playground')]:
            page.set_content(f'<link rel="stylesheet" href="{base}/lif-embed.css">'
                '<style>body { margin:0; padding:16px; }</style>'
                f'<div class="{wrapper}"><div><iframe src="{base}/{filename}.html"></iframe></div></div>')
            child = page.frames[-1]
            child.wait_for_function('window.NEAI_LAB_EXPORT !== undefined')
            for width in (390, 320, 1000):
                page.set_viewport_size({'width': width, 'height': 844})
                child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 2')
                assert child.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            print('PASS responsive book embed:', filename)
        assert not errors, errors
        browser.close()
finally:
    server.shutdown()
    server.server_close()
