"""Exercise the real built quiz and chapter embeds in a browser over HTTP.

Use the self-contained player plus actual book pages, not a duplicate UI. This
suite sends no student data anywhere and does not require an external account.
"""
from __future__ import annotations
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import tempfile
import threading

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BUILT = ROOT / '_build/html'
OUT = ROOT / '_build/exercise-qa'
PREFIX = os.environ.get('BASE_URL', '/Introduction-to-Neuromorphic-Embodied-AI').strip('/')
OUT.mkdir(parents=True, exist_ok=True)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check_speed_calibration(book, base):
    response = book.goto(base + '/chapters/animal-speed-cells/')
    assert response and response.ok
    selector = 'iframe[src*="speed-calibration.html"]'
    book.locator(selector).scroll_into_view_if_needed()
    lab = book.frame_locator(selector)
    lab.locator('[data-series="calibration"]').first.wait_for()
    assert lab.locator('[data-series="calibration"]').count() == 8
    assert lab.locator('[data-series="validation"]').count() == 9
    calibration = lab.locator('#calibration-error')
    validation = lab.locator('#validation-error')
    assert calibration.inner_text() == '2.14 Hz'
    assert validation.inner_text() == '2.05 Hz'
    assert lab.locator('[data-spike]').count() == 5
    lab.locator('#probe-speed').fill('0')
    assert lab.locator('#probe-rate').inner_text() == '0.00 Hz'
    assert lab.locator('[data-spike]').count() == 0
    lab.locator('#probe-speed').fill('25')
    before = lab.locator('[data-series="model"]').get_attribute('points')
    lab.locator('#gain').fill('0')
    assert lab.locator('[data-series="model"]').get_attribute('points') != before
    lab.get_by_role('button', name='Fit bias and gain').click()
    assert float(calibration.inner_text().split()[0]) < 0.7
    assert float(validation.inner_text().split()[0]) < 1.6
    fitted = lab.locator('#probe-rate').inner_text()
    lab.locator('#tau').fill('180')
    assert lab.locator('#probe-rate').inner_text() != fitted
    slowed = lab.locator('#probe-rate').inner_text()
    lab.locator('#threshold').fill('-48')
    assert lab.locator('#probe-rate').inner_text() != slowed
    with book.expect_download() as event:
        lab.get_by_role('link', name='Download binned data and model rates (CSV)').click()
    downloaded = event.value.path().read_text().splitlines()
    assert len(downloaded) == 11 and downloaded[1].startswith('0,5,92.64,231,')
    lab.get_by_role('button', name='Reset', exact=True).click()
    assert calibration.inner_text() == '2.14 Hz'
    assert lab.locator('[data-spike]').count() == 5
    book.set_viewport_size({'width': 390, 'height': 844})
    try:
        child = next(frame for frame in book.frames if 'speed-calibration.html' in frame.url)
        child.wait_for_function('document.documentElement.scrollWidth <= innerWidth + 1')
        child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 3')
    finally:
        book.set_viewport_size({'width': 1500, 'height': 1000})


def check_border_calibration(book, base):
    response = book.goto(base + '/chapters/animal-border-cells/')
    assert response and response.ok
    selector = 'iframe[src*="border-calibration.html"]'
    book.locator(selector).scroll_into_view_if_needed()
    lab = book.frame_locator(selector)
    lab.locator('[data-lidar-ray]').first.wait_for(state='attached')
    child = next(frame for frame in book.frames if 'border-calibration.html' in frame.url)
    assert 'recording=wall' in child.url
    assert lab.locator('#rat-spatial-count').inner_text() == '799 spikes'
    assert '11207-10070501' in lab.locator('[data-rat-unit]').first.inner_text()
    lab.get_by_role('button', name='Load fitted wall band').click()
    child.wait_for_function('document.querySelector("#spatial-test-error").value === "2.48 Hz"')
    assert lab.locator('#spatial-train-error').inner_text() == '2.13 Hz'
    assert lab.locator('#field-width-value').inner_text() == '16 cm'

    # Exercise the earlier two-field recording via its standalone URL.
    book.locator(selector).evaluate('frame => { frame.src = frame.src.split("?")[0]; }')
    child.wait_for_url('**/border-calibration.html')
    lab.locator('[data-lidar-ray]').first.wait_for(state='attached')
    rat_track = lab.locator('[data-spatial-track="rat"]')
    robot_track = lab.locator('[data-spatial-track="robot"]')
    rat_tiles = lab.locator('#rat-spatial-rate [data-spatial-rate]')
    robot_tiles = lab.locator('#robot-spatial-rate [data-spatial-rate]')
    assert rat_track.get_attribute('points') == robot_track.get_attribute('points')
    assert lab.locator('#rat-spatial-count').inner_text() == '1731 spikes'
    assert rat_tiles.count() == robot_tiles.count() == 100
    assert abs(max(map(float, rat_tiles.evaluate_all('(tiles) => tiles.map(t => t.dataset.spatialRate)'))) - 14.04) < .01
    train_error = lab.locator('#spatial-train-error')
    test_error = lab.locator('#spatial-test-error')
    original_train, original_test = train_error.inner_text(), test_error.inner_text()
    lab.get_by_role('button', name='Load fitted two-field example').click()
    child.wait_for_function('(original) => document.querySelector("#spatial-test-error").value !== original', arg=original_test)
    assert float(train_error.inner_text().split()[0]) < float(original_train.split()[0])
    assert float(test_error.inner_text().split()[0]) < 3
    trained = test_error.inner_text()
    lab.locator('#field-secondary').fill('0')
    child.wait_for_function('(trained) => document.querySelector("#spatial-test-error").value !== trained', arg=trained)
    assert float(test_error.inner_text().split()[0]) > float(trained.split()[0])
    lab.locator('#spatial-block').select_option('test')
    assert lab.locator('#spatial-clock').get_attribute('min') == '18000'
    lab.get_by_role('button', name='Play robot (20×)').click()
    child.wait_for_function('document.querySelector("#spatial-clock").valueAsNumber > 18000')
    lab.get_by_role('button', name='Pause replay').click()
    lab.locator('#spatial-mode').select_option('explore')
    assert rat_track.get_attribute('points') != robot_track.get_attribute('points')
    assert test_error.inner_text() == '—'
    lab.get_by_role('button', name='Reset', exact=True).click()
    assert lab.locator('[data-lidar-ray]').count() == 36
    assert lab.locator('[data-series="calibration"]').count() == 10
    assert lab.locator('[data-series="validation"]').count() == 10
    assert lab.locator('#forward-range').inner_text() == '20.0 cm'
    rate = lab.locator('#probe-rate').inner_text()
    assert lab.locator('[data-spike]').count() > 0
    lab.locator('#probe-yaw').fill('90')
    assert lab.locator('#forward-range').inner_text() == '80.0 cm'
    assert lab.locator('#sensed-distance').inner_text() == '20.0 cm'
    assert lab.locator('#probe-rate').inner_text() == rate
    lab.locator('#probe-distance').fill('95')
    assert lab.locator('#probe-rate').inner_text() == '0.00 Hz'
    lab.get_by_role('button', name='Reset').click()
    lab.get_by_role('button', name='Fit bias and gain').click()
    assert float(lab.locator('#validation-error').inner_text().split()[0]) < 2
    with book.expect_download() as event:
        lab.get_by_role('link', name='Download binned data and model rates (CSV)').click()
    rows = event.value.path().read_text().splitlines()
    assert len(rows) == 11 and rows[0].startswith('lidar_distance_low_cm,lidar_distance_high_cm,')
    lab.get_by_role('button', name='Run robot').click()
    child.wait_for_function('robot.time >= 1000')
    lab.get_by_role('button', name='Pause robot').click()
    assert lab.locator('[data-spike]').count() > 0
    assert lab.locator('#probe-rate-label').inner_text() == 'decoded spike rate'
    assert lab.locator('polyline[data-robot-path]').get_attribute('points').count(' ') > 10
    elapsed = child.evaluate('robot.time')
    lab.get_by_role('button', name='Step', exact=True).click()
    assert child.evaluate('robot.time') == elapsed + 40
    for clearance in (20, 30):
        lab.locator('#wall-clearance').fill(str(clearance))
        lab.get_by_role('button', name='Reset robot').click()
        assert lab.locator('#navigation-time').inner_text() == 'Time 0.00 s'
        assert lab.locator('#navigation-error').inner_text() == '6.0 cm'
        walls = child.evaluate('''() => {
            const visited = new Set();
            for (let i = 0; i < 900 && !robot.stop; i++) {
                navigationStep();
                visited.add(BorderNavigation.WALLS[robot.wallIndex]);
            }
            return [...visited];
        }''')
        assert walls == ['south', 'east', 'north', 'west']
        assert lab.locator('#navigation-state').inner_text() == 'Lap complete'
        assert abs(float(lab.locator('#navigation-error').inner_text().split()[0])) < 4
    lab.get_by_role('button', name='Manual probe').click()
    assert lab.locator('#probe-distance').is_visible()
    book.set_viewport_size({'width': 390, 'height': 844})
    try:
        child.wait_for_function('document.documentElement.scrollWidth <= innerWidth + 1')
        child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 3')
    finally:
        book.set_viewport_size({'width': 1500, 'height': 1000})


def answer_adaptive(player, question, *, correct):
    assert player.locator('#adaptive-question').inner_text() == question['prompt']
    choice = question['answer'] if correct else (question['answer'] + 1) % len(question['options'])
    player.locator(f'#adaptive-options input[value="{choice}"]').check()
    player.locator('#adaptive-submit').click()
    assert player.locator('#adaptive-feedback').get_attribute('data-result') == ('correct' if correct else 'wrong')
    assert player.locator('#adaptive-source').get_attribute('href') == question['sourceHref']


def check_adaptive_practice(browser, base, data):
    context = browser.new_context(viewport={'width': 1400, 'height': 960})
    try:
        book = context.new_page()
        player_page = context.new_page()
        chapters = data['adaptive']
        for topic, objectives in chapters.items():
            # The entry point for every numbered chapter is its own chapter-end iframe.
            chapter_path = objectives[0]['questions'][0]['sourceHref'].split('#')[0]
            origin = base.removesuffix('/' + PREFIX)
            response = book.goto(f'{origin}{chapter_path}#adaptive-practice-{topic}')
            assert response and response.ok, topic
            selector = 'iframe[src*="mode=adaptive"]'
            assert book.locator(selector).count() == 1, topic
            player = book.frame_locator(selector)
            player.locator('#adaptive-question').wait_for()
            assert player.locator('#adaptive-question').inner_text() == objectives[0]['questions'][0]['prompt']

            practice_url = base + f'/exercise-practice.html?topic={topic}&mode=adaptive'
            player_page.goto(practice_url)
            player_page.locator('#adaptive-content').wait_for()
            for index, objective in enumerate(objectives):
                questions = objective['questions']
                # For every concept, two misses yield two lessons and two fresh follow-ups.
                for question_index in range(2):
                    answer_adaptive(player_page, questions[question_index], correct=False)
                    lesson = objective['lessons'][question_index]
                    assert lesson['title'] in player_page.locator('#adaptive-lesson-title').inner_text()
                    assert player_page.locator('#adaptive-lesson-body').inner_text() == lesson['body']
                    assert player_page.locator('#adaptive-progress').get_attribute('value') == str(index)
                    if topic == 'ch1' and index == 0 and question_index == 0:
                        player_page.reload()
                        player_page.locator('#adaptive-lesson').wait_for()
                        assert player_page.locator('#adaptive-lesson-body').inner_text() == lesson['body']
                    player_page.get_by_role('button', name='Try a new question').click()

                answer_adaptive(player_page, questions[2], correct=True)
                assert player_page.locator('#adaptive-progress').get_attribute('value') == str(index)
                player_page.get_by_role('button', name='Check with another question').click()
                answer_adaptive(player_page, questions[3], correct=True)
                assert player_page.locator('#adaptive-feedback-title').inner_text() == 'Concept mastered'
                assert player_page.locator('#adaptive-progress').get_attribute('value') == str(index + 1)
                player_page.get_by_role('button', name='Continue chapter').click()
            assert player_page.locator('#adaptive-summary-title').inner_text() == 'Chapter practice mastered'
            player_page.reload()
            player_page.locator('#adaptive-summary-title').wait_for()
            assert player_page.locator('#adaptive-progress').get_attribute('value') == str(len(objectives))

        # In a new profile, a miss breaks the streak, and exhausting the bank does not grant mastery.
        fresh = browser.new_context(viewport={'width': 390, 'height': 844})
        try:
            mobile = fresh.new_page()
            target = next(o for o in chapters['ch8'] if o['id'] == 'border-readout')
            chapter_path = target['questions'][0]['sourceHref'].split('#')[0]
            mobile.goto(origin + chapter_path + '#adaptive-practice-ch8')
            mobile.locator(selector).wait_for()
            player = mobile.frame_locator(selector)
            player.get_by_text('Concepts in this chapter').click()
            player.get_by_role('button', name=target['title'], exact=False).click()
            for idx, question in enumerate(target['questions']):
                answer_adaptive(player, question, correct=idx in (0, len(target['questions']) - 1))
                if idx < len(target['questions']) - 1:
                    player.locator('#adaptive-next').click()
            assert player.locator('#adaptive-summary-title').inner_text() == 'More review needed'
            assert player.locator('#adaptive-progress').get_attribute('value') == '0'
            child = next(frame for frame in mobile.frames if 'mode=adaptive' in frame.url)
            child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 3')
            assert child.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            player.locator('#adaptive-repeat').click()
            assert player.locator('#adaptive-question').inner_text() == target['questions'][0]['prompt']
        finally:
            fresh.close()
    finally:
        context.close()
    return sum(map(len, chapters.values()))


def check_one_beam_lidar(book, base):
    response = book.goto(base + '/notebooks/lidar-encoding/#lab-3-one-beam')
    assert response and response.ok
    selector = 'iframe[src$="/lidar-wall-interactive.html"]'
    book.locator(selector).scroll_into_view_if_needed()
    lab = book.frame_locator(selector)
    slider = lab.locator('#robot-position')
    slider.wait_for()
    child = next(frame for frame in book.frames if frame.url.endswith('/lidar-wall-interactive.html'))
    for x, rate, count in ((0, 14, 14), (1, 23, 23), (2, 32, 32), (2.5, 36.5, 36), (3, 41, 41)):
        slider.evaluate("(input, x) => {input.value = x; input.dispatchEvent(new Event('input'));}", x)
        assert lab.locator('#distance-math').inner_text() == f'4.00 − {x:.2f} = {4-x:.2f} m'
        assert lab.locator('#rate-value').inner_text() == f'{rate:.2f} Hz'
        assert lab.locator('#spikes line').count() == count
        if x == 2:
            assert lab.locator('#current-value').inner_text() == '195.23 pA'
            assert lab.locator('#period-math').inner_text() == '29.25 + 2.00 = 31.25 ms per cycle'
            assert ' 28.00 L' in lab.locator('#voltage-trace').get_attribute('d')

    slider.press('ArrowLeft')
    assert slider.input_value() == '2.999'
    lab.locator('#reset').click()
    lab.locator('#play').click()
    child.wait_for_function('document.querySelector("#robot-position").valueAsNumber > 0.2')
    lab.get_by_role('button', name='Pause').click()
    paused = float(slider.input_value())
    assert 0.2 < paused < 3 and not paused.is_integer()
    book.wait_for_timeout(180)
    assert float(slider.input_value()) == paused
    lab.locator('#play').click()
    lab.get_by_role('button', name='Replay approach').wait_for(timeout=10000)
    assert slider.input_value() == '3'
    assert lab.locator('#rate-value').inner_text() == '41.00 Hz'

    slider.evaluate("input => {input.value = 2; input.dispatchEvent(new Event('input'));}")
    lab.locator('main').screenshot(path=str(OUT / 'lidar-wall-desktop.png'))
    for width in (390, 320):
        book.set_viewport_size({'width': width, 'height': 844})
        child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 2')
        assert child.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
        if width == 390:
            lab.locator('main').screenshot(path=str(OUT / 'lidar-wall-mobile.png'))
    book.set_viewport_size({'width': 1500, 'height': 1000})


def check_speed_bumps(book, base):
    response = book.goto(base + '/notebooks/vibration-encoding/#lab-4-speed-bumps')
    assert response and response.ok
    selector = 'iframe[src$="/vibration-bumps-interactive.html"]'
    book.locator(selector).scroll_into_view_if_needed()
    lab = book.frame_locator(selector)
    slider = lab.locator('#run-time')
    slider.wait_for()
    child = next(frame for frame in book.frames if frame.url.endswith('/vibration-bumps-interactive.html'))
    assert lab.locator('#cue-value').inner_text() == 'Calibrating'
    assert lab.locator('#rms-value').inner_text() == '—'
    assert lab.locator('#current-value').inner_text() == '0.00 pA'
    assert lab.locator('#voltage-value').inner_text() == '−65.00 mV'
    assert lab.locator('#spike-count').inner_text() == '0'

    def seek(t):
        slider.evaluate("(input, t) => {input.value = t; input.dispatchEvent(new Event('input'));}", t)

    seek(1.33)
    assert lab.locator('#cue-value').inner_text() == 'Detected'
    assert lab.locator('#spike-count').inner_text() == '0'
    seek(1.35)
    assert lab.locator('#spike-count').inner_text() == '1'

    crests = ((1.5, 8.31, 1.03, 386.76, 10), (2, 8.31, 1.04, 390.32, 40),
              (3, 7.56, 1.56, 584.39, 76), (3.5, 7.56, 1.55, 580.83, 122))
    for t, imu, rms, current, spikes in crests:
        seek(t)
        assert lab.locator('#imu-value').inner_text() == f'{imu:.2f} m/s²', t
        assert lab.locator('#rms-value').inner_text() == f'{rms:.2f} m/s²', t
        assert lab.locator('#current-value').inner_text() == f'{current:.2f} pA', t
        assert lab.locator('#spike-count').inner_text() == str(spikes), t
        assert lab.locator('#cue-value').inner_text() == 'Detected', t
        imu_cursor = lab.locator('#imu-plot .playhead').get_attribute('x1')
        assert imu_cursor == lab.locator('#rms-plot .playhead').get_attribute('x1'), t
        assert imu_cursor == lab.locator('#spike-plot .playhead').get_attribute('x1'), t
    assert lab.locator('#rms-plot rect.cue-band').count() == 4

    seek(1.5)
    assert lab.locator('#voltage-value').inner_text() == '−55.58 mV'
    assert lab.locator('#voltage-plot .trace').get_attribute('d').count('L') > 300
    first_crest = lab.locator('#front-wheel').get_attribute('transform')
    seek(2)
    assert first_crest == lab.locator('#rear-wheel').get_attribute('transform')
    seek(4)
    assert lab.locator('#cue-value').inner_text() == 'Below threshold'
    lab.get_by_role('button', name='Play run').click()
    child.wait_for_function('document.querySelector("#run-time").valueAsNumber > 4.05')
    lab.get_by_role('button', name='Pause').click()
    paused = slider.input_value()
    book.wait_for_timeout(120)
    assert slider.input_value() == paused
    lab.get_by_role('button', name='Play run').click()
    lab.get_by_role('button', name='Replay run').wait_for()
    assert slider.input_value() == '4.5'
    assert lab.locator('#spike-count').inner_text() == '152'
    assert lab.locator('#spike-plot .lif-spike').count() == 152
    lab.locator('main').screenshot(path=str(OUT / 'speed-bumps-desktop.png'))
    lab.get_by_role('button', name='Reset').click()
    assert slider.input_value() == '0'
    assert lab.locator('#spike-count').inner_text() == '0'

    for width in (390, 320):
        book.set_viewport_size({'width': width, 'height': 844})
        child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 2')
        assert child.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
        if width == 390:
            seek(3.5)
            lab.locator('main').screenshot(path=str(OUT / 'speed-bumps-mobile.png'))
    book.set_viewport_size({'width': 1500, 'height': 1000})


def check_fear_conditioning(book, base):
    response = book.goto(base + '/notebooks/hebbian-learning/#lab-5-fear-conditioning')
    assert response and response.ok
    selector = 'iframe[src$="/fear-conditioning-interactive.html"]'
    book.locator(selector).scroll_into_view_if_needed()
    lab = book.frame_locator(selector)
    slider = lab.locator('#trial-time')
    slider.wait_for()
    child = next(frame for frame in book.frames if frame.url.endswith('/fear-conditioning-interactive.html'))
    assert lab.locator('#circuit-title').inner_text() == 'Neural network architecture'

    def seek(t):
        slider.evaluate("(input, t) => {input.value = t; input.dispatchEvent(new Event('input'));}", t)

    def robot_x():
        transform = lab.locator('#robot').get_attribute('transform')
        return float(transform.removeprefix('translate(').split()[0])

    cases = (
        (0, 'true', 'false', '60.00 pA', '0', '0.00 m', '0.050'),
        (1, 'false', 'true', '250.00 pA', '24', '−0.20 m', '0.050'),
        (2, 'true', 'true', '390.38 pA', '42', '−0.20 m', '0.732'),
        (3, 'true', 'false', '196.34 pA', '16', '−0.20 m', '0.732'),
    )
    initial_edge_width = lab.locator('#conditional-edge').evaluate('edge => parseFloat(getComputedStyle(edge).strokeWidth)')
    for step, light, vibration, current, spikes, position, weight in cases:
        lab.locator(f'button[data-step="{step}"]').click()
        start_x = robot_x()
        assert lab.locator('#light-face').get_attribute('data-on') == light
        assert lab.locator('#vibration-waves').get_attribute('data-on') == vibration
        assert lab.locator('#visual-pathway').get_attribute('data-active') == light
        assert lab.locator('#vibration-pathway').get_attribute('data-active') == vibration
        assert lab.locator('#conditional-edge').get_attribute('data-active') == light
        assert lab.locator('#unconditional-edge').get_attribute('data-active') == vibration
        assert lab.locator('#visual-cue').inner_text() == f'CS x = {int(light == "true")}'
        assert lab.locator('#vibration-cue').inner_text() == f'US u = {int(vibration == "true")}'
        assert lab.locator('#unconditional-weight').inner_text() == '1.000'
        assert lab.locator('#current-value').inner_text() == current
        if step == 2:
            assert lab.locator('#weight-value').inner_text() == '0.702'
        seek(0.499)
        assert robot_x() == start_x
        seek(2.5)
        assert lab.locator('#spike-count').inner_text() == spikes
        assert lab.locator('#probe-plot line.spike').count() == int(spikes)
        assert lab.locator('#position-value').inner_text() == position
        assert lab.locator('#weight-value').inner_text() == weight
        assert lab.locator('#motor-controller').get_attribute('data-active') == 'false'
        assert robot_x() == start_x if step == 0 else robot_x() < start_x
    assert lab.locator('#conditional-edge').evaluate('edge => parseFloat(getComputedStyle(edge).strokeWidth)') > initial_edge_width

    lab.locator('button[data-step="2"]').click()
    pairs = lab.locator('#pairings')
    pairs.evaluate("input => {input.value = 6; input.dispatchEvent(new Event('input'));}")
    lab.locator('button[data-step="3"]').click()
    seek(2.5)
    assert lab.locator('#spike-count').inner_text() == '0'
    assert lab.locator('#position-value').inner_text() == '0.00 m'
    lab.locator('button[data-step="2"]').click()
    pairs.press('ArrowRight')
    lab.locator('button[data-step="3"]').click()
    seek(2.5)
    assert int(lab.locator('#spike-count').inner_text()) >= 3
    assert lab.locator('#position-value').inner_text() == '−0.20 m'

    seek(1.1)
    assert lab.locator('#reverse-arrow').get_attribute('data-on') == 'true'
    assert lab.locator('#motor-controller').get_attribute('data-active') == 'true'
    lab.locator('main').screenshot(path=str(OUT / 'fear-conditioning-desktop.png'))
    for width in (390, 320):
        book.set_viewport_size({'width': width, 'height': 844})
        child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 2')
        assert child.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
        if width == 390:
            lab.locator('main').screenshot(path=str(OUT / 'fear-conditioning-mobile.png'))
    lab.get_by_role('button', name='Restart trial').click()
    lab.get_by_role('button', name='Play trial').click()
    child.wait_for_function('document.querySelector("#trial-time").valueAsNumber > 0.55')
    lab.get_by_role('button', name='Pause').click()
    paused = slider.input_value()
    book.wait_for_timeout(120)
    assert slider.input_value() == paused
    book.set_viewport_size({'width': 1500, 'height': 1000})


def check_head_direction_maze(book, base):
    book.set_viewport_size({'width': 1348, 'height': 926})
    response = book.goto(base + '/notebooks/head-direction-cells/#lab-8-round-maze')
    assert response and response.ok
    simulator_url = '/head-direction-interactive.html?view=cell-ring-circuit'
    selector = f'iframe[src$="{simulator_url}"]'
    heading = book.locator('#lab-8-round-maze')
    assert 'Interactive three-ring head-direction model' in heading.inner_text()
    direct_link = book.get_by_role('link', name='Open the full-width three-ring demo')
    assert direct_link.get_attribute('href').endswith(simulator_url)
    assert direct_link.bounding_box()['y'] < book.locator(selector).bounding_box()['y']
    book.locator(selector).scroll_into_view_if_needed()
    lab = book.frame_locator(selector)
    lab.locator('#yaw-control').wait_for()
    child = next(frame for frame in book.frames if frame.url.endswith(simulator_url))
    assert lab.locator('#architecture-title').inner_text() == 'Three-ring network'
    maze_box = lab.locator('#maze-heading').bounding_box()
    architecture_box = lab.locator('#architecture-title').bounding_box()
    assert abs(maze_box['y'] - architecture_box['y']) < 2
    assert architecture_box['x'] > maze_box['x']
    rings = lab.locator('#population g[data-radius]').evaluate_all('''groups => groups.map(group => {
        const east = group.querySelector('[data-preferred="0"]');
        const west = group.querySelector('[data-preferred="180"]');
        return [(east.cx.baseVal.value + west.cx.baseVal.value) / 2, east.cy.baseVal.value,
                (east.cx.baseVal.value - west.cx.baseVal.value) / 2];
    })''')
    assert len(rings) == 3 and len({(x, y) for x, y, _ in rings}) == 1
    assert rings[0][2] > rings[1][2] > rings[2][2]
    assert rings[0][2] - rings[1][2] > rings[1][2] - rings[2][2]
    assert lab.locator('#population .input-node').count() == 3
    for group, (cx, cy, radius) in zip(('hd', 'ccw', 'cw'), rings):
        assert lab.locator(f'.{group}-cell').count() == 36
        east = lab.locator(f'.{group}-cell[data-preferred="0"]')
        assert float(east.get_attribute('cx')) == cx + radius
        assert float(east.get_attribute('cy')) == cy
        assert (east.get_attribute('fill') == 'white') == (group != 'hd')

    def degrees(id):
        return float(lab.locator(f'#{id}').get_attribute('data-degrees'))

    def wait_for_position(position):
        child.wait_for_function(
            "position => document.getElementById('position').textContent === position", arg=position,
        )

    def wait_for_note(note):
        child.wait_for_function(
            "note => document.getElementById('motion-status').textContent === note", arg=note,
        )

    def max_rate(group):
        return lab.locator(f'.{group}-cell').evaluate_all(
            "cells => Math.max(...cells.map(cell => +cell.dataset.rate))",
        )

    lab.locator('#forward').click()
    wait_for_note('Step complete.')
    wait_for_position('x 0.25 m, y −1.15 m')
    assert abs(degrees('decoded-yaw')) < 0.2
    lab.locator('#reverse').click()
    wait_for_note('Step complete.')
    wait_for_position('x 0.00 m, y −1.15 m')
    assert abs(degrees('gyro-rate')) < 0.2

    lab.locator('#left').click()
    child.wait_for_function(
        "() => [...document.querySelectorAll('.ccw-cell')].some(cell => +cell.dataset.rate > 5)",
    )
    assert abs(degrees('gyro-rate') - 30) < 0.1
    assert lab.locator('#ahv-left').get_attribute('data-active') == 'true'
    assert lab.locator('#ahv-right').get_attribute('data-active') == 'false'
    assert max_rate('cw') < 0.1
    wait_for_note('Turn complete.')
    child.wait_for_function("Math.abs(+document.getElementById('heading-error').dataset.degrees) < 2")
    assert abs(degrees('pose-yaw') - 90) < 0.1
    assert abs(degrees('decoded-yaw') - 90) < 2

    wrap_error = child.evaluate('''() => {
        const ring = HeadDirectionModel.createRing("rate");
        const omega = Math.PI / 6;
        for (let step = 0; step < 6500; step++) ring.step(omega);
        for (let step = 0; step < 750; step++) ring.step(0);
        return Math.atan2(Math.sin(ring.decode() - omega * 6.5),
                          Math.cos(ring.decode() - omega * 6.5)) * 180 / Math.PI;
    }''')
    assert abs(wrap_error) < 4

    # Drive through the center and stop with chassis clearance at the outer wall.
    for step in range(1, 12):
        expected_y = f'{-1.15 + step * 0.25:.2f}'.replace('-', '−')
        lab.locator('#forward').click()
        wait_for_note('Step complete.')
        wait_for_position(f'x 0.00 m, y {expected_y} m')
    lab.locator('#forward').click()
    wait_for_note('Wall reached.')
    assert lab.locator('#position').inner_text() == 'x 0.00 m, y 1.80 m'

    lab.locator('#reset').click()
    lab.get_by_label('LIF spikes').check()
    lab.locator('#right').click()
    child.wait_for_function(
        "document.getElementById('raster').dataset.spikeCounts.split(',').map(Number)[2] > 2",
    )
    hd, ccw, cw = map(int, lab.locator('#raster').get_attribute('data-spike-counts').split(','))
    assert hd > 0 and cw > 2 and ccw == 0
    lab.locator('main').screenshot(path=str(OUT / 'head-direction-maze-desktop.png'))
    wait_for_note('Turn complete.')
    child.wait_for_function("Math.abs(+document.getElementById('heading-error').dataset.degrees) < 15")
    assert abs(degrees('pose-yaw') + 90) < 0.1

    lab.locator('#reset').click()
    lab.get_by_label('Firing rates').check()
    lab.locator('#gyro-bias').evaluate("input => input.value = 8")
    child.wait_for_function("+document.getElementById('heading-error').dataset.degrees > 22")
    assert abs(degrees('pose-yaw')) < 0.1
    lab.get_by_label('Visual landmark').check()
    child.wait_for_function("Math.abs(+document.getElementById('heading-error').dataset.degrees) < 11")
    assert lab.locator('#cue-ray').get_attribute('visibility') == 'visible'
    assert lab.locator('#cue-input').get_attribute('data-active') == 'true'
    lab.get_by_label('Visual landmark').uncheck()
    lab.locator('#gyro-bias').evaluate("input => input.value = 0")

    exploration = child.evaluate('''() => {
        let state = 173;
        const random = () => {
            state = (Math.imul(1664525, state) + 1013904223) >>> 0;
            return state / 4294967296;
        };
        let x = 0, y = -1.15, yaw = 0, left = 0, right = 0, nearCenter = 0;
        for (let i = 0; i < 200; i++) {
            const {heading, distance} = planExplorationLeg({x, y, yaw}, random);
            const dx = Math.cos(heading), dy = Math.sin(heading);
            const closest = Math.max(0, Math.min(distance, -x * dx - y * dy));
            if (Math.hypot(x + closest * dx, y + closest * dy) < 0.3) nearCenter++;
            x += distance * dx;
            y += distance * dy;
            if (Math.hypot(x, y) > 1.8 + 1e-8) return null;
            const turn = wrap(heading - yaw);
            if (turn > 0.1) left++;
            if (turn < -0.1) right++;
            yaw = heading;
        }
        return {left, right, nearCenter};
    }''')
    assert exploration and exploration['left'] > 20 and exploration['right'] > 20
    assert exploration['nearCenter'] > 0

    stopped_position = lab.locator('#position').inner_text()
    lab.get_by_role('button', name='Explore maze').click()
    child.wait_for_function(
        'start => document.getElementById("position").textContent !== start', arg=stopped_position,
    )
    lab.get_by_role('button', name='Pause exploration').click()
    stopped = lab.locator('#robot').get_attribute('transform')
    book.wait_for_timeout(120)
    assert lab.locator('#robot').get_attribute('transform') == stopped
    lab.get_by_role('button', name='Resume exploration').click()
    child.wait_for_function(
        'start => document.getElementById("robot").getAttribute("transform") !== start', arg=stopped,
    )
    lab.get_by_role('button', name='Pause exploration').click()
    target = (round(degrees('pose-yaw')) + 42 + 180) % 360 - 180
    lab.locator('#yaw-control').evaluate(
        "(input, target) => {input.value = target; input.dispatchEvent(new Event('input'));}", target,
    )
    wait_for_note('Turn complete.')
    assert abs(degrees('pose-yaw') - target) < 0.1
    assert lab.get_by_role('button', name='Explore maze').is_visible()

    lab.get_by_label('LIF spikes').check()
    for width in (390, 320):
        book.set_viewport_size({'width': width, 'height': 844})
        child.wait_for_function('document.querySelector("main").getBoundingClientRect().height <= innerHeight + 2')
        assert child.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
        if width == 390:
            lab.locator('main').screenshot(path=str(OUT / 'head-direction-maze-mobile.png'))
    book.set_viewport_size({'width': 1500, 'height': 1000})


def run_checks(base: str) -> dict:
    with sync_playwright() as pw:
        launch = dict(headless=True, args=['--no-sandbox'])
        if os.environ.get('PLAYWRIGHT_CHROMIUM_PATH'):
            launch['executable_path'] = os.environ['PLAYWRIGHT_CHROMIUM_PATH']
        browser = pw.chromium.launch(**launch)
        try:
            context = browser.new_context(viewport={'width': 1100, 'height': 1000})
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(base + '/exercise-practice.html?topic=all')
            data = page.evaluate('practiceTestData')
            assert len(data['questions']) == 120
            for q in data['questions']:
                page.select_option('#jump', q['id'])
                page.locator('#options input').nth(q['answer']).check()
                assert page.locator('#feedback-title').inner_text() == 'Correct', q['id']
                assert page.locator('#explanation').inner_text() == q['explanation']
                assert page.locator('#source').get_attribute('href') == q['sourceHref']
                assert page.locator('label[data-state="correct"]').count() == 1
            assert 'First try: 120 / 120 attempted' in page.locator('#stats').inner_text()
            page.select_option('#filter', 'unanswered')
            assert page.locator('#empty').is_visible()
            page.locator('#show-all').click()
            assert page.locator('#jump option').count() == 120
            for q in data['questions']:
                page.select_option('#jump', q['id'])
                page.locator('#options input').nth((q['answer'] + 1) % 4).check()
                assert page.locator('#feedback-title').inner_text() == 'Not quite', q['id']
                assert page.locator('label[data-state="wrong"]').count() == 1
                assert page.locator('label[data-state="correct"]').count() == 1
            assert 'First try: 120 / 120 attempted' in page.locator('#stats').inner_text()
            assert not errors, errors

            # Independent profile: retries must not inflate the first-try score.
            c2 = browser.new_context(viewport={'width': 1000, 'height': 900})
            p2 = c2.new_page()
            p2.goto(base + '/exercise-practice.html?topic=ch8&q=ch8-001')
            q = next(q for q in data['questions'] if q['id'] == 'ch8-001')
            p2.locator('#options input').nth((q['answer'] + 1) % 4).check()
            assert p2.locator('#feedback-title').inner_text() == 'Not quite'
            assert '15 m' in p2.locator('#correct-answer').inner_text()
            p2.locator('#retry').click()
            assert p2.locator('#feedback').is_hidden()
            p2.locator('#options input').nth(q['answer']).check()
            assert 'First try: 0 / 1 attempted' in p2.locator('#stats').inner_text()
            p2.reload()
            assert p2.locator('#feedback-title').inner_text() == 'Correct'
            assert 'First try: 0 / 1 attempted' in p2.locator('#stats').inner_text()
            p2.locator('#next').click()
            p2.locator('#reveal').click()
            assert p2.locator('#feedback-title').inner_text() == 'Answer revealed'
            assert 'Revealed before trying: 1' in p2.locator('#stats').inner_text()
            p2.select_option('#filter', 'missed')
            assert p2.locator('#jump option').count() == 2
            p2.select_option('#filter', 'all')
            p2.select_option('#topic', 'ch1')
            assert p2.locator('#jump option').count() == 12
            p2.locator('#options input').first.check()
            p2.select_option('#topic', 'ch8')
            p2.once('dialog', lambda d: d.accept())
            p2.locator('#reset').click()
            assert 'Progress: 0 / 16' in p2.locator('#stats').inner_text()
            p2.select_option('#topic', 'ch1')
            assert 'Progress: 1 / 12' in p2.locator('#stats').inner_text()
            p2.select_option('#topic', 'ch8')
            p2.select_option('#filter', 'calculation')
            assert p2.locator('#jump option').count() == 9
            before = sorted(p2.locator('#jump option').evaluate_all('(xs)=>xs.map(x=>x.value)'))
            p2.locator('#shuffle').click()
            after = sorted(p2.locator('#jump option').evaluate_all('(xs)=>xs.map(x=>x.value)'))
            assert before == after

            # Missing or restricted browser storage must not disable self-study.
            blocked = browser.new_context()
            blocked.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})")
            b = blocked.new_page()
            b.goto(base + '/exercise-practice.html?topic=ch2')
            assert b.locator('#storage-warning').is_visible()
            b.locator('#options input').first.check()
            assert b.locator('#feedback').is_visible()

            # Verify the actual book page and its responsive same-origin iframe.
            display = browser.new_context(viewport={'width': 1500, 'height': 1000})
            book = display.new_page()
            check_one_beam_lidar(book, base)
            check_speed_bumps(book, base)
            check_fear_conditioning(book, base)
            check_head_direction_maze(book, base)
            check_speed_calibration(book, base)
            check_border_calibration(book, base)
            response = book.goto(base + '/exercises/ch8/')
            assert response and response.status == 200
            frame_element = book.locator('iframe[src*="exercise-practice.html"]')
            frame_element.wait_for()
            fr = book.frame_locator('iframe[src*="exercise-practice.html"]')
            fr.locator('#options input').nth(q['answer']).check()
            assert fr.locator('#feedback-title').inner_text() == 'Correct'
            book.wait_for_timeout(600)
            frame_element.scroll_into_view_if_needed()
            book.screenshot(path=str(OUT / 'exercise-center-desktop.png'), full_page=False)
            for width in [390, 320]:
                book.set_viewport_size({'width': width, 'height': 844})
                book.wait_for_timeout(600)
                frame_element.scroll_into_view_if_needed()
                metrics = book.evaluate("""()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')].map(e=>({e,r:e.getBoundingClientRect()})).filter(({e,r})=>r.right>innerWidth+1&&r.width>0).slice(0,25).map(({e,r})=>({tag:e.tagName,cls:String(e.className),text:e.innerText?.slice(0,80),left:r.left,right:r.right,width:r.width}))})""")
                (OUT / f'layout-{width}.json').write_text(json.dumps(metrics, indent=2))
                book.screenshot(path=str(OUT / f'book-{width}.png'), full_page=False)
                assert metrics['scroll'] <= width + 1, json.dumps(metrics)
                child = next(f for f in book.frames if 'exercise-practice.html' in f.url)
                assert child.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), width
                assert child.evaluate('document.querySelector("main").getBoundingClientRect().height <= innerHeight+3'), width
                if width == 390:
                    book.screenshot(path=str(OUT / 'exercise-center-mobile.png'), full_page=False)
                    child.locator('main').screenshot(path=str(OUT / 'practice-card-mobile.png'))
            book.set_viewport_size({'width': 1500, 'height': 1000})
            book.wait_for_timeout(300)
            assert book.locator('details').count() == 16
            first = book.locator('details').first
            assert first.get_attribute('open') is None
            first.locator('summary').click()
            assert first.get_attribute('open') is not None
            first.screenshot(path=str(OUT / 'written-answer-expanded.png'))
            assert book.locator('.katex-error').count() == 0

            # Static answer dropdowns remain useful when scripting is disabled.
            nojs = browser.new_context(java_script_enabled=False)
            readable = nojs.new_page()
            r = readable.goto(base + '/exercises/question-bank/')
            assert r and r.status == 200
            assert readable.locator('details').count() == 120
            readable.locator('details summary').first.click()
            assert readable.locator('details').first.get_attribute('open') is not None
            assert readable.locator('.katex-error').count() == 0
            home = book.goto(base + '/exercises/')
            assert home and home.status == 200
            assert book.locator('iframe[src*="exercise-practice.html"]').count() == 1
            book.screenshot(path=str(OUT / 'exercise-center-home.png'), full_page=False)
            assert not errors, errors
            adaptive_count = check_adaptive_practice(browser, base, data)
            return {
                'correct_answer_paths': 120, 'incorrect_answer_paths': 120,
                'written_exercise_count': 96, 'readable_choice_answers': 120,
                'adaptive_concepts_verified': adaptive_count,
                'verified': ['source links', 'retry', 'reveal', 'first-attempt accounting',
                             'reload persistence', 'topic-scoped reset', 'filters', 'shuffle',
                             'storage unavailable fallback', 'actual chapter iframe resizing',
                             '390px and 320px overflow', 'collapsed answers', 'no-JavaScript answers'],
                'page_errors': errors,
            }
        finally:
            browser.close()


if __name__ == '__main__':
    assert (BUILT / 'exercise-practice.html').is_file(), 'Build the textbook first'
    with tempfile.TemporaryDirectory(prefix='neai-practice-http-') as directory:
        link = Path(directory) / PREFIX
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(BUILT, target_is_directory=True)
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=directory))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = run_checks(f'http://127.0.0.1:{server.server_port}/{PREFIX}')
            (OUT / 'report.json').write_text(json.dumps(result, indent=2) + '\n')
            print('Interactive browser QA passed:', json.dumps(result))
        finally:
            server.shutdown()
            server.server_close()
