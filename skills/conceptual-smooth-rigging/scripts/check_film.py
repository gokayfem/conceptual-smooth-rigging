#!/usr/bin/env python3
"""Read-only checks for local constant-frame-rate films. Requires FFmpeg and ffprobe."""
import argparse
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

# Exclude playlist, concat, image-sequence and network protocols/demuxers.
FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi"
ENV = {k: v for k, v in os.environ.items() if k != 'FFREPORT'}


def positive(value):
    try:
        rate = Fraction(value)
    except (TypeError, ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError('Expected a positive number or fraction')
    if rate <= 0:
        raise argparse.ArgumentTypeError('Expected a positive number or fraction')
    return rate


def size(value):
    if not re.fullmatch(r"[1-9]\d*[xX][1-9]\d*", value):
        raise argparse.ArgumentTypeError("Expected WIDTHxHEIGHT")
    return tuple(map(int, value.lower().split("x")))


def hold(value):
    if not re.fullmatch(r"[1-9]\d*-[1-9]\d*", value):
        raise argparse.ArgumentTypeError("Use inclusive frame numbers such as 41-88")
    start, end = map(int, value.split("-"))
    if end <= start:
        raise argparse.ArgumentTypeError("The last hold frame must follow the first")
    return start, end


def arguments():
    p = argparse.ArgumentParser(description=__doc__, epilog=(
        'Frames start at 1 in presentation order. JSON goes to stdout. '
        'Exit 0 for pass or review, 1 for failure or strict review, 2 for invalid input or missing tools.'))
    p.add_argument('film', help="Local MOV, MP4, Matroska, WebM or AVI file")
    p.add_argument('--fps', type=positive, help='Expected constant rate, e.g. 30000/1001')
    p.add_argument('--size', type=size, help='Expected encoded width and height, e.g. 1920x1080')
    p.add_argument('--frames', type=int, help='Expected decoded frame count')
    p.add_argument('--duration', type=positive, help='Expected video duration in seconds')
    p.add_argument('--audio', choices=('required', 'optional', 'absent'), default='optional')
    p.add_argument('--sample-rate', type=int)
    p.add_argument('--channels', type=int)
    p.add_argument('--sync-tolerance', type=float, default=.05,
                   help='Audio start/end difference that calls for review, in seconds')
    p.add_argument('--cut', action='append', type=int, default=[],
                   help='First frame of an intentional shot change, repeatable')
    p.add_argument('--join', action='append', type=int, default=[],
                   help='First frame after a chunk boundary, repeatable')
    p.add_argument('--hold', action='append', type=hold, default=[],
                   help='Deliberate hold A-B inclusive, repeatable')
    p.add_argument('--chunk-frames', type=int, help='Regular chunk size counting from frame 1')
    p.add_argument('--min-still', type=int, default=3, help='Minimum frames in a near-still run')
    p.add_argument('--still-mae', type=float, default=.15, help='Maximum mean gray difference for a near-repeat')
    p.add_argument('--cut-mae', type=float, default=28., help='Absolute cut threshold, supplemented by local spikes')
    p.add_argument('--strict', action='store_true', help='Exit 1 on findings requiring review')
    a = p.parse_args()
    if any(v is not None and v <= 0 for v in (a.frames, a.sample_rate, a.channels, a.chunk_frames)):
        p.error('Expected a positive count or rate')
    if a.audio == 'absent' and (a.sample_rate or a.channels):
        p.error('Audio expectations conflict')
    if a.min_still < 2 or not math.isfinite(a.sync_tolerance) or a.sync_tolerance < 0:
        p.error('Invalid minimum run length or timing tolerance')
    if not 0 <= a.still_mae < a.cut_mae <= 255:
        p.error('Expected 0 <= still-mae < cut-mae <= 255')
    return a


def media_input(path):
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', path) and not (os.name == 'nt' and re.match(r'^[a-zA-Z]:[/\\]', path)):
        raise ValueError('URLs and protocol inputs are unsupported')
    if path.startswith(('//', '\\\\')):
        raise ValueError('Use a local regular file')
    src = Path(path).resolve(strict=True)
    if not src.is_file() or str(src).startswith(('//', '\\\\')):
        raise ValueError('Use a local regular file')
    return ['-protocol_whitelist', 'file', '-format_whitelist', FORMATS, '-i', str(src)]


def probe(args, src):
    job = subprocess.run(['ffprobe', '-v', 'error', *args, '-of', 'json', *src],
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV)
    if job.returncode or job.stderr.strip():
        raise RuntimeError(job.stderr[:800].decode(errors='replace').strip() or 'ffprobe failed')
    return json.loads(job.stdout)


def events(stream, src):
    fields = ('packet=pts,dts,flags:'
              'frame=pts,best_effort_timestamp,width,height,duration,pkt_duration,nb_samples,channels:'
              'frame_side_data=:packet_side_data=')
    data = probe(['-select_streams', str(stream['index']), '-show_packets', '-show_frames',
                  '-show_entries', fields], src)
    items = data.get('packets_and_frames', [])
    frames = [q for q in items if q.get('type') == 'frame']
    packets = [q for q in items if q.get('type') == 'packet']
    if not frames or not packets:
        raise RuntimeError('No decodable frames or packets for stream ' + str(stream['index']))
    return frames, packets


def rate(value):
    try:
        r = Fraction(value)
        return r if r > 0 else None
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def cadence(ticks, sizes, step):
    """Compare adjacent and cumulative intervals. step is ticks per sample."""
    num, den = step.numerator, step.denominator
    # Allow one tick on inexact grids, e.g. 60 Hz video in a millisecond time base.
    allowance = 0 if all(k*num % den == 0 for k in sizes) else den
    elapsed, first, worst, bad = 0, ticks[0], 0, []
    for i in range(1, len(ticks)):
        elapsed += sizes[i - 1]
        increment = ticks[i] - ticks[i - 1]
        drift = (ticks[i] - first)*den - elapsed*num
        gap = increment*den - sizes[i - 1]*num
        worst = max(worst, abs(drift))
        if increment <= 0 or abs(drift) > allowance or abs(gap) > allowance:
            bad.append(i + 1)
    return dict(bad_intervals=len(bad), first_bad_indices=bad[:16],
                max_abs_drift_ticks=round(worst/den, 5), tolerance_ticks=allowance//den)


def inspect_stream(stream, src, opts, errors, review):
    kind = stream['codec_type']
    video = kind == 'video'
    frames, packets = events(stream, src)
    tick = rate(stream.get('time_base'))
    if tick is None:
        raise RuntimeError('No usable ' + kind + ' time base')
    n = len(frames)
    discarded = sum('D' in p.get('flags', '') for p in packets)
    corrupt = sum('C' in p.get('flags', '') for p in packets)
    unknown_flags = sum('flags' not in p for p in packets)
    dts = [p['dts'] for p in packets if 'dts' in p]
    source = [p['pts'] for p in packets if 'pts' in p and 'D' not in p.get('flags', '')]
    report = dict(index=stream['index'], codec=stream.get('codec_name'), time_base=str(tick),
                  decoded_frames=n, packets=len(packets), discard_flagged=discarded,
                  corrupt_flagged=corrupt, packets_missing_flags=unknown_flags,
                  packets_missing_dts=len(packets) - len(dts),
                  reversals_in_packet_pts=sum(a > b for a, b in zip(source, source[1:])))
    if corrupt:
        errors.append(kind + ' packets flagged corrupt')
    if any(b < a for a, b in zip(dts, dts[1:])):
        errors.append(kind + ' packet decode timestamps went backward')
    if unknown_flags:
        review.append(kind + ' packet flags incomplete')
    if video:
        width, height = stream['width'], stream['height']
        sizes = [1]*n
        avg, nominal = rate(stream.get('avg_frame_rate')), rate(stream.get('r_frame_rate'))
        frequency = opts.fps or avg or nominal
        report.update(size=[width, height], checked_fps=str(frequency) if frequency else None,
                      avg_frame_rate=stream.get('avg_frame_rate'), nominal_rate=stream.get('r_frame_rate'),
                      pixel_format=stream.get('pix_fmt'), sample_aspect_ratio=stream.get('sample_aspect_ratio'),
                      field_order=stream.get('field_order'), color_space=stream.get('color_space'),
                      transfer=stream.get('color_transfer'), primaries=stream.get('color_primaries'))
        if opts.frames and n != opts.frames:
            errors.append('Video frame count differs from the requested count')
        if str(stream.get('nb_frames', '')).isdigit() and int(stream['nb_frames']) != n:
            review.append('Declared video frame count differs from the decoded frame count')
        if (opts.size and opts.size != (width, height)) or any(
                (q.get('width'), q.get('height')) != (width, height) for q in frames):
            errors.append('Unexpected or changing video dimensions')
        if opts.fps and avg and opts.fps != avg:
            review.append('Declared average rate differs from requested rate. Check measured cadence.')
    else:
        hz, ch = int(stream['sample_rate']), int(stream['channels'])
        sizes = [int(f['nb_samples']) for f in frames]
        frequency = Fraction(hz)
        report.update(rate_hz=hz, channels=ch, layout=stream.get('channel_layout'),
                      decoded_samples_per_channel=sum(sizes))
        if (opts.sample_rate and opts.sample_rate != hz) or (opts.channels and opts.channels != ch):
            errors.append('Audio does not match requested sample rate or channel count')
        if min(sizes) <= 0 or any(f.get('channels', ch) != ch for f in frames):
            errors.append('Invalid or changing audio frames')
    pts = [q.get('pts', q.get('best_effort_timestamp')) for q in frames]
    fallback = sum('pts' not in q for q in frames)
    report['frames_missing_pts'] = fallback
    if not frequency or None in pts:
        errors.append(kind + ' timing could not be checked')
        return report, None
    if fallback:
        review.append(kind + ' timing partly inferred by decoder')
    one = 1/frequency
    measured = cadence(pts, sizes, one/tick)
    report['frame_cadence'] = measured
    if measured['bad_intervals']:
        errors.append(kind + ' presentation cadence is inconsistent with the checked rate')
    if video:
        report['sorted_packet_pts_match_frames'] = None
        if len(source) == n and len(source) == len(packets) - discarded:
            report['sorted_packet_pts_match_frames'] = sorted(source) == pts
            if not report['sorted_packet_pts_match_frames']:
                review.append('Sorted packet timestamps differ from decoded frame timestamps')
        else:
            review.append('Cannot verify one presentation timestamp per video packet')
        if tick > one:
            review.append('Video clock resolution is coarser than one frame')
    last = frames[-1]
    tail = int(last.get('duration', last.get('pkt_duration', 0)))
    report['last_frame_duration_ticks'] = tail or None
    step = sizes[-1]*one
    if video and tail > 0 and abs(tail*tick - step) > tick*measured['tolerance_ticks']:
        errors.append('Final video frame has unexpected duration')
    if video and tail <= 0:
        review.append('Final video frame duration inferred from rate')
    if tail > 0:
        step = tail*tick if video else min(step, tail*tick)
    start = pts[0]*tick
    end = pts[-1]*tick + step
    report.update(start_s=float(start), end_s=float(end), duration_s=float(end - start))
    duration_tolerance = min(one/2, max(tick, Fraction(1, 1000000)))
    if video and opts.duration and abs(end - start - opts.duration) > duration_tolerance:
        errors.append('Video duration differs from requested duration')
    return report, (start, end)


def compare(src, index):
    """One gray sample per decoded film frame, without FPS resampling."""
    part = 64*36
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', *src, '-map', f'0:{index}',
           '-vf', 'scale=64:36:flags=area,format=gray', '-fps_mode', 'passthrough',
           '-pix_fmt', 'gray', '-f', 'rawvideo', 'pipe:1']
    diffs = []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, env=ENV) as decoder:
        try:
            prev = None
            while True:
                frame = decoder.stdout.read(part)
                if not frame:
                    break
                if len(frame) != part:
                    raise RuntimeError('Truncated preview frame')
                value = sum(abs(a - b) for a, b in zip(frame, prev))/part if prev else 0.
                diffs.append(value)
                prev = frame
            if decoder.wait() != 0:
                raise RuntimeError('FFmpeg video decode failed. See stderr.')
        finally:
            if decoder.poll() is None:
                decoder.kill()
    return diffs


def inspect_images(diffs, args, review):
    n = len(diffs)
    edits = set(args.cut)
    joins = set(args.join)
    if args.chunk_frames:
        joins.update(range(args.chunk_frames + 1, n + 1, args.chunk_frames))
    boundaries = joins | edits
    if any(i < 2 or i > n for i in boundaries) or any(b > n for a, b in args.hold):
        raise ValueError('Cut, join or hold outside the decoded film. Boundaries start at frame 2.')
    held = {k for start, end in args.hold for k in range(start + 1, end + 1)}
    first = None
    quiet, cuts, steps = [], [], []
    still_pairs = 0
    for k, x in enumerate(diffs[1:], 2):
        quiet_pair = x <= args.still_mae
        if quiet_pair and k in held:
            still_pairs += 1
        if quiet_pair and k not in held:
            if first is None:
                first = k - 1
        elif first is not None:
            if k - first >= args.min_still:
                quiet.append([first, k - 1])
            first = None
        nearby = diffs[max(1, k - 6):k - 1] + diffs[k:k + 5]
        median = statistics.median(nearby) if nearby else x
        spike = x >= args.cut_mae or x >= max(6., 4.*median)
        if spike and k not in edits:
            cuts.append(k)
        if k in boundaries:
            finding = None
            if k in joins and k not in edits:
                if spike or x >= max(4., 3.*median):
                    finding = 'large change'
                elif quiet_pair and k not in held:
                    finding = 'near-repeat'
            steps.append(dict(frame=k, join=k in joins, cut=k in edits, mae=round(x, 3),
                              nearby_median=round(median, 3), spike=spike, finding=finding))
    if first is not None and n - first + 1 >= args.min_still:
        quiet.append([first, n])
    if quiet:
        review.append('Unmarked near-still runs')
    if cuts:
        review.append('Possible unmarked cuts or flashes')
    if any(row['finding'] for row in steps):
        review.append('Unexpected visual changes at chunk boundaries')
    return dict(preview_frames=n, preview_size=[64, 36], min_still=args.min_still,
                still_mae=args.still_mae, cut_mae=args.cut_mae,
                unmarked_near_still=quiet, possible_unmarked_cuts=cuts,
                allowed_holds=sorted(args.hold), near_repeat_pairs_in_holds=still_pairs, boundaries=steps)


def run(args):
    missing = [tool for tool in ('ffprobe', 'ffmpeg') if not shutil.which(tool)]
    if missing:
        return dict(status='unavailable', missing_tools=missing), 2
    src = media_input(args.film)
    streams = probe(['-show_streams'], src)['streams']
    videos = [s for s in streams if s.get('codec_type') == 'video' and not s.get('disposition', {}).get('attached_pic')]
    audios = [s for s in streams if s.get('codec_type') == 'audio']
    if not videos:
        raise RuntimeError('No video stream found')
    errors, review = [], []
    r = dict(file=Path(src[-1]).name, errors=errors, review=review, audio=None,
           expected=dict(fps=str(args.fps) if args.fps else None, size=args.size, frames=args.frames,
                         duration_s=float(args.duration) if args.duration else None, audio=args.audio,
                         sample_rate=args.sample_rate, channels=args.channels))
    if len(videos) > 1 or len(audios) > 1:
        review.append('Extra streams present. Only the first video and first audio are checked.')
    r['video'], video_time = inspect_stream(videos[0], src, args, errors, review)
    if audios:
        if args.audio == 'absent':
            errors.append('Unexpected audio')
        r['audio'], audio_time = inspect_stream(audios[0], src, args, errors, review)
        if video_time and audio_time:
            delta = [float(a - b) for a, b in zip(audio_time, video_time)]
            r['audio_minus_video_s'] = dict(start=delta[0], end=delta[1])
            if max(map(abs, delta)) > args.sync_tolerance:
                review.append('Audio and video time ranges differ')
    elif args.audio == 'required' or args.sample_rate or args.channels:
        errors.append('Expected audio is missing')
    diffs = compare(src, videos[0]['index'])
    if r['video']['decoded_frames'] != len(diffs):
        errors.append('Independent video decode returned a different frame count')
    r['images'] = inspect_images(diffs, args, review)
    r['status'] = 'fail' if errors else 'review' if review else 'pass'
    return r, int(bool(errors or (review and args.strict)))


if __name__ == '__main__':
    opts = arguments()
    try:
        result, code = run(opts)
    except (RuntimeError, KeyError, ZeroDivisionError) as exc:
        result, code = dict(status='fail', errors=[str(exc)]), 1
    except (OSError, ValueError) as exc:
        result, code = dict(status='invalid', errors=[str(exc)]), 2
    print(json.dumps(result, indent=2, allow_nan=False))
    sys.exit(code)
