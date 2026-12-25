#!/usr/bin/env python3
"""FO-120: read every native coded frame of each steady outer-symbol interval.

Usage: python3 chat-activity-badge-film-reader.py VIDEO RUN OUT.json
The motion check supplies global capture boxes and calibrated steady/end marks.
No resizing, frame-rate conversion or re-encoding. ffmpeg only decodes/crops.
Working/waiting/failed-running must change actual symbol pixels; held failure,
paused/cancelled and Reduced Motion must stay still after entry. Complete's entry is retained for visual draw-on review separately.
Stopping bar: reproduced real false passes/product bugs stop; other tool issues
are recorded on TOOL-ISSUES.md. No motion verdict without a finished GPU run,
calibrated marks and a film that kept up with the page's own frames.
"""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

LEAST_SHARE_OF_PAGE_FRAMES = .95
LONGEST_HOLD = .1
TWO_FRAMES = 2 / 60
LEAST_FRESH_SHARE = .9
LEAST_MOVING_PIXELS = 5


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def decode(video, start, end, box):
    x, y = math.floor(box['x']), math.floor(box['y'])
    w = math.ceil(box['x'] + box['width']) - x
    h = math.ceil(box['y'] + box['height']) - y
    if min(x, y) < 0 or min(w, h) < 1:
        raise ValueError('invalid capture box')
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(video),
           '-t', str(end - start), '-vf', f'crop={w}:{h}:{x}:{y}:exact=1',
           '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    r = subprocess.run(cmd, capture_output=True, check=True)
    size = w * h * 3
    if len(r.stdout) % size:
        raise ValueError('partial decoded frame')
    return w, h, [r.stdout[k:k+size] for k in range(0, len(r.stdout), size)]


def picture_times(video):
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'packet=pts_time:format=start_time', '-of', 'json', str(video)]))
    opening = float(probe['format']['start_time'])
    return sorted(float(packet['pts_time']) - opening for packet in probe['packets'])


def longest_hold(times, start, end):
    edges = [start, *(t for t in times if start < t < end), end]
    return max(b - a for a, b in zip(edges, edges[1:]))


def changed(a, b, tolerance=24):
    return sum(max(abs(a[i+k] - b[i+k]) for k in range(3)) > tolerance
               for i in range(0, len(a), 3))


def main():
    video, run, out = map(Path, sys.argv[1:4])
    summary = json.loads((run/'summary.json').read_text())
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,r_frame_rate,avg_frame_rate,nb_frames:format=duration',
        '-of', 'json', str(video)]))
    stream = probe['streams'][0]
    if summary.get('stopped') or not summary.get('ok'):
        raise ValueError('recording run did not finish successfully')
    if not summary.get('calibration', {}).get('calibrated'):
        raise ValueError('video marks were not calibrated to a sync flash')
    recording = summary.get('recording') or {}
    encoder = recording.get('encoder') or ''
    if not any(name in encoder.lower() for name in ('vaapi', 'nvenc', 'qsv', 'amf')):
        raise ValueError(f'expected a Windows/Nas1 GPU encoder, got {encoder!r}')
    if summary.get('dpr') != 1:
        raise ValueError('native capture boxes require the film protocol DPR of 1')
    marks = {m['label']: m['at'] for m in summary.get('marks', [])
             if not any(m.get(k) for k in ('beforeStart', 'pastEnd', 'afterStop'))}
    times = picture_times(video)
    rows = []
    for p in sorted(run.glob('fo120-motion-*.json')):
        rows.extend(json.loads(p.read_text()))
    if not rows:
        raise ValueError('no motion rows')
    results = []
    for row in rows:
        tag = row['tag']
        if not row.get('captureBox'):
            raise ValueError(f'{tag}: no global capture box')
        begins, start, end = (marks.get(f'{tag} {edge}') for edge in ('begins', 'steady', 'ends'))
        if not all(isinstance(mark, (int, float)) for mark in (begins, start, end)) or not begins <= start < end:
            raise ValueError(f'{tag}: missing calibrated begin/steady/end marks')
        page = row.get('clearance') or {}
        if 'longestPause' not in page:
            raise ValueError(f'{tag}: the run did not count the frames and pauses of the page')
        recorded, drawn = sum(start <= t < end for t in times), page['frames']
        hold, pause = longest_hold(times, start, end), page['longestPause'] / 1000
        start, end = start + .05, end - .05
        shown = max((t for t in times if t <= start), default=None)
        if shown is None or shown <= begins or times[-1] < end:
            raise ValueError(f'{tag}: the film has no picture of this state')
        w, h, frames = decode(video, shown - .001, end, row['captureBox'])
        delta = [changed(frames[0], f) for f in frames]
        maximum = max(delta)
        fresh = sum(changed(a, b, 2) > 0 for a, b in zip(frames, frames[1:])) / max(1, len(frames) - 1)
        expected = row.get('nativeExpectation', 'motion')
        keeps_up = expected != 'motion' or len(frames) >= 30 and recorded >= drawn * LEAST_SHARE_OF_PAGE_FRAMES \
            and hold <= max(LONGEST_HOLD, pause + TWO_FRAMES)
        ok = keeps_up and (maximum >= LEAST_MOVING_PIXELS) == (expected == 'motion')
        result = dict(tag=tag, expectation=expected, start=start, end=end, frames=len(frames),
            width=w, height=h, max_changed_pixels=maximum, different_frames=sum(d > 1 for d in delta),
            recorded_pictures=recorded, page_frames=drawn,
            longest_hold_ms=round(hold * 1000), longest_page_pause_ms=round(pause * 1000), fresh_share=round(fresh, 3), ok=ok)
        results.append(result)
        print(f"{'PASS' if ok else 'FAIL'} {tag}: {len(frames)} native frames, max {maximum} changed pixels ({expected}); "
              f"{recorded} pictures of {drawn} page frames, longest hold {hold * 1000:.0f} ms (page {pause * 1000:.0f} ms), {fresh:.0%} fresh")
    liveliest = max((r for r in results if r['expectation'] == 'motion'), key=lambda r: r['fresh_share'], default=None)
    repeats = liveliest is not None and liveliest['fresh_share'] < LEAST_FRESH_SHARE
    if repeats:
        print(f"FAIL the film repeats pictures: even in {liveliest['tag']} only {liveliest['fresh_share']:.0%} differ from the one before")
    report = dict(video=str(video), video_sha256=digest(video), run=str(run),
        stream=stream, encoder=encoder, calibration=summary['calibration'],
        rows=results, liveliest=liveliest and liveliest['tag'], ok=not repeats and all(r['ok'] for r in results),
        limitation='Native steady-interval pixel evidence. Entry/draw-on and clearance also require the retained film/entry frames.')
    out.write_text(json.dumps(report, indent=2)+'\n')
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
