#!/usr/bin/env python3
"""FO-120: read every native coded frame of each steady outer-symbol interval.

Usage: python3 chat-activity-badge-film-reader.py VIDEO RUN OUT.json | --selftest
The motion check paints a number into every page frame of an interval and records
when it drew each one; the film is held against exactly those frames.
No resizing, frame-rate conversion or re-encoding. ffmpeg only decodes/crops.
Working/waiting/failed-running must change actual symbol pixels; held failure,
paused/cancelled and Reduced Motion must stay still after entry. Complete's entry is retained for visual draw-on review separately.
Stopping bar: reproduced real false passes/product bugs stop; other tool issues
are recorded on TOOL-ISSUES.md. No motion verdict without a finished GPU run
and a film that shows the page's own frames.
"""
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

REFRESH = 1 / 60
LEAST_BRIEF_REFRESHES = 30
LEAST_SHARE_ON_FILM = .95
LONGEST_LOSS = .1
LARGEST_DRIFT = .1
LATEST_PICTURE = .25
LEAST_MOVING_PIXELS = 8


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def decode(video, box, pixels, start=None, end=None):
    x, y = math.floor(box['x']), math.floor(box['y'])
    w = math.ceil(box['x'] + box['width']) - x
    h = math.ceil(box['y'] + box['height']) - y
    if min(x, y) < 0 or min(w, h) < 1:
        raise ValueError('invalid capture box')
    seek = [] if start is None else ['-ss', str(start)]
    length = [] if end is None else ['-t', str(end - (start or 0))]
    cmd = ['ffmpeg', '-v', 'error', *seek, '-i', str(video), *length, '-map', '0:v:0',
           '-vf', f'crop={w}:{h}:{x}:{y}:exact=1',
           '-fps_mode', 'passthrough', '-pix_fmt', pixels, '-f', 'rawvideo', '-']
    r = subprocess.run(cmd, capture_output=True, check=True)
    size = w * h * {'rgb24': 3, 'gray': 1}[pixels]
    if len(r.stdout) % size:
        raise ValueError('partial decoded frame')
    return w, h, [r.stdout[k:k+size] for k in range(0, len(r.stdout), size)]


def picture_times(video):
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'packet=pts_time:format=start_time', '-of', 'json', str(video)]))
    opening = float(probe['format']['start_time'])
    return sorted(float(packet['pts_time']) - opening for packet in probe['packets'])


def number_on(picture, w, h):
    cells = w // h
    bits = (cells - 2) // 2
    edge = h // 4
    digits = []
    for cell in range(cells):
        ink = [picture[row * w + col] for row in range(edge, h - edge) for col in range(cell * h + edge, (cell + 1) * h - edge)]
        light = sum(ink) / len(ink)
        if 80 < light < 176:
            return None
        digits.append(light > 128)
    sync, number, opposite = digits[:2], digits[2:2 + bits], digits[2 + bits:]
    if sync != [True, False] or any(a == b for a, b in zip(number, opposite)):
        return None
    return sum(bit << i for i, bit in enumerate(number))


def numbered_pictures(video, box):
    times = picture_times(video)
    w, h, pictures = decode(video, box, 'gray')
    if len(pictures) != len(times):
        raise ValueError(f'the film decodes to {len(pictures)} pictures, but holds {len(times)}')
    return [(at, number_on(picture, w, h)) for at, picture in zip(times, pictures)]


def first_shown(film):
    shown = {}
    for at, number in film:
        if number is not None:
            shown.setdefault(number, at)
    return shown


def page_to_film(drawn, shown):
    lags = [shown[number] - at for number, at in drawn if number in shown]
    if not lags:
        raise ValueError('the film shows none of the frames that this run numbered')
    return statistics.median(lags)


def pictures_of(drawn, film):
    numbers = {number for number, _ in drawn}
    return [(at, number) for at, number in film if number in numbers]


def held_against_the_page(drawn, film, lag):
    mine = pictures_of(drawn, film)
    shown = first_shown(mine)
    ends = [at for _, at in drawn[1:]] + [drawn[-1][1] + REFRESH]
    judged = sum(end - at for (_, at), end in zip(drawn, ends) if end - at <= 1.5 * REFRESH) / REFRESH
    lost, longest, k = 0, 0, 0
    while k < len(drawn):
        if drawn[k][0] in shown:
            k += 1
            continue
        first = k
        while k < len(drawn) and drawn[k][0] not in shown:
            k += 1
        again = drawn[k][1] if k < len(drawn) else ends[-1]
        longest = max(longest, again - drawn[first][1])
        refreshes = round((again - drawn[max(0, first - 1)][1]) / REFRESH)
        lost += min(k - first, refreshes - 1 if first else refreshes)
    share = 1 - lost / judged if judged else 0
    drift = abs(page_to_film(drawn, shown) - lag) if shown else 0
    late = max((shown[number] - lag - end for (number, _), end in zip(drawn, ends) if number in shown), default=0)
    faults = []
    if judged < LEAST_BRIEF_REFRESHES:
        faults.append(f'could not be judged: only {judged:.0f} refreshes of the page had a frame of their own')
    elif share < LEAST_SHARE_ON_FILM:
        faults.append(f'{lost} of {judged:.0f} pictures that the page drew are not on the film')
    if longest > LONGEST_LOSS:
        faults.append(f'{longest * 1000:.0f} ms of the page are not on the film')
    if any(b < a for (_, a), (_, b) in zip(mine, mine[1:])):
        faults.append('the pictures are not in the order in which the page drew them')
    if drift > LARGEST_DRIFT:
        faults.append(f'the pictures stand {drift * 1000:.0f} ms from where the page drew them')
    if late > LATEST_PICTURE:
        faults.append(f'a picture came {late * 1000:.0f} ms after the page had gone on to the next one')
    return mine, faults, dict(page_frames=len(drawn), on_film=len(shown), judged=round(judged), lost=lost,
        share_on_film=round(share, 3), longest_loss_ms=round(longest * 1000), drift_ms=round(drift * 1000), latest_ms=round(late * 1000))


def changed(a, b, tolerance=24):
    return sum(max(abs(a[i+k] - b[i+k]) for k in range(3)) > tolerance
               for i in range(0, len(a), 3))


def changes_from_the_farthest(pictures):
    farthest = max(pictures, key=lambda picture: changed(pictures[0], picture))
    return [changed(farthest, picture) for picture in pictures]


def symbol_faults(maximum, expected):
    if expected == 'motion' and maximum < LEAST_MOVING_PIXELS:
        return [f'the symbol does not move: at most {maximum} pixels change']
    if expected == 'still' and maximum >= LEAST_MOVING_PIXELS:
        return [f'the symbol moves: {maximum} pixels change']
    return []


def usable(summary):
    if summary.get('stopped') or not summary.get('ok'):
        raise ValueError('recording run did not finish successfully')
    if not summary.get('calibration', {}).get('calibrated'):
        raise ValueError('video marks were not calibrated to a sync flash')
    recording = summary.get('recording') or {}
    encoder = recording.get('encoder') or ''
    if not any(name in encoder.lower() for name in ('vaapi', 'nvenc', 'qsv', 'amf')):
        raise ValueError(f'expected a Windows/Nas1 GPU encoder, got {encoder!r}')
    stop = recording.get('stop') or {}
    for said in (stop.get('status'), (stop.get('recording') or {}).get('status')):
        if said not in (None, 'complete'):
            raise ValueError(f'the recorder says that this recording is {said}')
    if summary.get('dpr') != 1:
        raise ValueError('native capture boxes require the film protocol DPR of 1')
    return encoder


def overlap(a, b):
    return all(a[at] < b[at] + b[size] and b[at] < a[at] + a[size] for at, size in (('x', 'width'), ('y', 'height')))


def rows_of(page):
    for row in page:
        if not row.get('captureBox') or not row.get('numberBox') or not row.get('drawn'):
            raise ValueError(f"{row['tag']}: the run did not number the frames of this state, or has no capture box")
        if overlap(row['captureBox'], row['numberBox']):
            raise ValueError(f"{row['tag']}: the frame number covers the symbol")
        if row.get('nativeExpectation') not in ('motion', 'still'):
            raise ValueError(f"{row['tag']}: neither motion nor stillness is expected here")
    return [dict(row, drawn=[(number, milliseconds / 1000) for number, milliseconds in row['drawn']]) for row in page]


def judge_page(video, page):
    rows = rows_of(page)
    film = numbered_pictures(video, rows[0]['numberBox'])
    lag = page_to_film([frame for row in rows for frame in row['drawn']], first_shown(film))
    for row in rows:
        expected = row['nativeExpectation']
        mine, faults, result = held_against_the_page(row['drawn'], film, lag)
        if mine:
            start, end = mine[0][0], mine[-1][0]
            w, h, frames = decode(video, row['captureBox'], 'rgb24', max(0, start - .001), end + .001)
            delta = changes_from_the_farthest(frames)
            faults += symbol_faults(max(delta), expected)
            result.update(start=start, end=end, frames=len(frames), width=w, height=h, max_changed_pixels=max(delta),
                different_frames=sum(d >= LEAST_MOVING_PIXELS for d in delta))
        else:
            faults.append('no picture of this state is on the film')
        print(f"{'FAIL' if faults else 'PASS'} {row['tag']} ({expected}): {'; '.join(faults) or 'as the page drew it'}; "
              f"{result['on_film']} of {result['page_frames']} page frames on the film, {result.get('max_changed_pixels', 0)} pixels change at most")
        yield dict(tag=row['tag'], expectation=expected, **result, faults=faults, ok=not faults)


def main():
    video, run, out = map(Path, sys.argv[1:4])
    summary = json.loads((run/'summary.json').read_text())
    encoder = usable(summary)
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,r_frame_rate,avg_frame_rate,nb_frames:format=duration',
        '-of', 'json', str(video)]))
    pages = [json.loads(p.read_text()) for p in sorted(run.glob('fo120-motion-*.json'))]
    if not any(row.get('nativeExpectation') == 'motion' for page in pages for row in page):
        raise ValueError('no motion rows')
    results = [result for page in pages for result in judge_page(video, page)]
    report = dict(video=str(video), video_sha256=digest(video), run=str(run),
        stream=probe['streams'][0], encoder=encoder, calibration=summary['calibration'],
        rows=results, ok=all(r['ok'] for r in results),
        limitation='Native steady-interval pixel evidence. Entry/draw-on and clearance also require the retained film/entry frames.')
    out.write_text(json.dumps(report, indent=2)+'\n')
    return 0 if report['ok'] else 1


def refused(what, act, *given):
    try:
        act(*given)
    except ValueError as error:
        assert what in str(error), (what, str(error))
    else:
        raise AssertionError(f'accepted, though: {what}')


def selftest():
    def page(*refreshes, first=1):
        at, drawn = 5000.0, []
        for k, long in enumerate(refreshes):
            drawn.append((first + k, at / 1000))
            at += long * REFRESH * 1000
        return drawn

    def film_of(drawn, lost=(), speed=1.0, rate=60, late=0.0):
        start, stop = drawn[0][1], drawn[-1][1]
        film = []
        for tick in range(round((stop - start) * rate) + 1):
            at = start + tick / rate + 1e-6
            if tick not in lost:
                film.append((2 + (at - start) * speed + late, max(number for number, drew in drawn if drew <= at)))
        return film

    def said(drawn, film, lag=None):
        return held_against_the_page(drawn, film, 2 - drawn[0][1] if lag is None else lag)[1]

    def only(what, faults):
        assert len(faults) == 1 and faults[0].startswith(what), (what, faults)

    steady = page(*[1] * 144)
    assert said(steady, film_of(steady)) == []
    assert said(steady, film_of(steady, lost=range(5, 140, 20))) == []
    only('8 of 144 pictures that the page drew are not on the film', said(steady, film_of(steady, lost=range(5, 146, 18))))
    assert said(steady, film_of(steady, lost=range(50, 55))) == []
    only('117 ms of the page are not on the film', said(steady, film_of(steady, lost=range(50, 57))))
    only('117 ms of the page are not on the film', said(steady, film_of(steady, lost=range(0, 7))))
    longer = page(*[1] * 170)
    only('117 ms of the page are not on the film', said(longer, film_of(longer, lost=[*range(50, 57), 100])))
    only('117 ms of the page are not on the film', said(longer, film_of(longer, lost=range(163, 170))))

    pausing = page(*[1] * 60, 17, *[1] * 60)
    assert said(pausing, film_of(pausing)) == []
    only('283 ms of the page are not on the film', said(pausing, [(at, number) for at, number in film_of(pausing) if number != 61]))

    busy = page(*[1, 3] * 36)
    assert said(busy, film_of(busy)) == []
    assert said(busy, film_of(busy, lost=range(2, 144, 4))) == []
    only('24 of 73 pictures', said(page(*[1, 3] * 72), film_of(page(*[1, 3] * 72), lost=range(1, 288, 3))))
    assert said(busy, [(at, number) for at, number in film_of(busy) if number != 30]) == []
    only('2 of 37 pictures', said(busy, [(at, number) for at, number in film_of(busy) if number not in (30, 40)]))
    slow = page(*[1, 3] * 28)
    only('could not be judged: only 29 refreshes of the page had a frame of their own', said(slow, film_of(slow)))
    assert said(page(*[1, 3] * 29), film_of(page(*[1, 3] * 29))) == []

    fast = page(*[.25] * 576)
    assert said(fast, film_of(fast)) == []
    only('72 of 145 pictures', said(fast, film_of(fast, rate=30)))
    only('8 of 145 pictures', said(fast, film_of(fast, lost=[*range(0, 4), *range(140, 144)])))

    swapped = film_of(steady)
    swapped[70], swapped[71] = (swapped[70][0], swapped[71][1]), (swapped[71][0], swapped[70][1])
    only('the pictures are not in the order', said(steady, swapped))
    only('the pictures stand 110 ms', said(steady, film_of(steady, late=.11)))
    only('the pictures stand 110 ms', said(steady, film_of(steady, late=-.11)))
    assert said(steady, film_of(steady, late=.09)) == said(steady, film_of(steady, late=-.09)) == []
    only('the pictures stand 1', said(steady, film_of(steady, speed=1.1)))
    def screen_waits(seconds):
        return [(max(at, 3 + seconds) if number > 60 else at, number) for at, number in film_of(steady)]

    assert said(steady, screen_waits(.26)) == []
    only('a picture came 263 ms after', said(steady, screen_waits(.28)))
    assert said(pausing, [(at + .28 * (number == 61), number) for at, number in film_of(pausing) if number != 61 or at < 3.001]) == []

    assert pictures_of(steady, [(1.9, 0), (1.95, None), *film_of(steady), (9.1, 145)]) == film_of(steady)
    assert page_to_film(steady, first_shown(film_of(steady))) - (2 - steady[0][1]) < 1e-5
    assert page_to_film(steady[:3], {1: 9.0, 2: 9.5, 3: 9.1}) == 9.1 - steady[2][1]
    assert first_shown([(1.0, 4), (1.2, 4), (1.3, None), (1.4, 5)]) == {4: 1.0, 5: 1.4}
    refused('shows none of the frames', page_to_film, steady, first_shown([(1.0, None), (2.0, 900)]))

    def strip(digits, ink=(0, 255)):
        return bytes(ink[digit] for _ in range(12) for digit in digits for _ in range(12))

    number = [1, 0, 1, 1, 0, 1]
    cells = [1, 0, *number, *(1 - d for d in number)]
    assert number_on(strip(cells), 12 * len(cells), 12) == 0b101101
    assert number_on(strip(cells, ink=(70, 190)), 12 * len(cells), 12) == 0b101101
    assert number_on(strip(cells, ink=(90, 190)), 12 * len(cells), 12) is None
    assert number_on(strip([0, 0, *cells[2:]]), 12 * len(cells), 12) is None
    assert number_on(strip([*cells[:-1], 1 - cells[-1]]), 12 * len(cells), 12) is None

    def picture(*lit):
        return b''.join(bytes([255 if pixel in lit else 0] * 3) for pixel in range(40))

    left, middle, right = picture(*range(0, 6)), picture(*range(6, 9)), picture(*range(20, 26))
    assert changes_from_the_farthest([middle, left, right]) == [9, 0, 12]
    assert changes_from_the_farthest([left, left]) == [0, 0]
    assert symbol_faults(8, 'motion') == symbol_faults(7, 'still') == []
    only('the symbol does not move', symbol_faults(7, 'motion'))
    only('the symbol moves', symbol_faults(8, 'still'))

    recording = dict(encoder='h264_vaapi', stop=dict(status='complete', recording=dict(status='complete')))
    good = dict(ok=True, stopped=None, calibration=dict(calibrated=True), recording=recording, dpr=1)
    assert usable(good) == 'h264_vaapi'
    assert usable({**good, 'recording': dict(encoder='hevc_nvenc')}) == 'hevc_nvenc'
    for what, change in (('did not finish', dict(ok=False)), ('did not finish', dict(stopped='SIGTERM')),
                         ('not calibrated', dict(calibration={})), ('GPU encoder', dict(recording=dict(encoder='libx264'))),
                         ('DPR of 1', dict(dpr=2)), ('recording is failed', dict(recording={**recording, 'stop': dict(status='failed')})),
                         ('recording is orphaned', dict(recording={**recording, 'stop': dict(status='complete', recording=dict(status='orphaned'))}))):
        refused(what, usable, {**good, **change})

    row = dict(tag='a state', captureBox=dict(x=0, y=12, width=20, height=20), numberBox=dict(x=0, y=0, width=504, height=12), drawn=[[7, 1500.5], [8, 1517]], nativeExpectation='still')
    assert rows_of([row]) == [{**row, 'drawn': [(7, 1.5005), (8, 1.517)]}]
    for part in ('captureBox', 'numberBox', 'drawn'):
        refused('did not number the frames', rows_of, [{**row, part: None}])
    for box in (dict(x=0, y=11.5, width=20, height=20), dict(x=503, y=0, width=20, height=20)):
        refused('the frame number covers the symbol', rows_of, [{**row, 'captureBox': box}])
    assert len(rows_of([{**row, 'captureBox': dict(x=504, y=0, width=20, height=20)}])) == 1
    refused('neither motion nor stillness', rows_of, [{**row, 'nativeExpectation': None}])
    print('PASS chat-activity-badge-film-reader: lost, late, repeated, swapped and unreadable pictures, busy and fast pages, moving and still symbols, unusable runs')
    return 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        sys.exit(selftest())
    if len(sys.argv) != 4:
        sys.exit('usage: chat-activity-badge-film-reader.py VIDEO RUN OUT.json | --selftest')
    sys.exit(main())
