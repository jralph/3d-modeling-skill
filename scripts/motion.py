"""Measure a sampled animation clip and bind it to the review ledger. Python 3.9+.

A trace holds world-space points per sample, so any tool or engine can write one.
The measurements find joint, contact and timing faults. They cannot judge whether a move looks natural.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from assembly_index import local
from decisions import note as text
from detail import need, sha

# Working values. Record a reason in the clip plan to change one.
LIMITS = dict(
    wrist_little_deg=35, wrist_thumb_deg=20, wrist_flex_deg=58,
    foot_slide_mm=10, grip_drift_mm=5, strike_deg=30, target_mm=50,
    contact_s=1/60, loop_mm=5, joint_range_deg=5, idle_range_deg=1)
POSES = dict(
    attack=('ready', 'load', 'contact', 'follow', 'recover'),
    locomotion=('plant-left', 'passing-left', 'plant-right', 'passing-right'),
    idle=('rest', 'shift', 'return'),
    action=('ready', 'action', 'recover'))
NOTES = ('weight', 'flow', 'joints', 'grip', 'feet', 'timing', 'recovery', 'bodies')
SIDES = ('left', 'right')
ANGLES = ('front', 'side')
TRACE_FPS = 30


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def poses(clip):
    return list(POSES[clip['type']]) + list(clip.get('extra_poses', []))


def views(clip):
    """Every still needed at grey and textured, mapped to the reference it is compared with."""
    result = {}
    for body in clip['bodies']:
        for pose in poses(clip):
            for angle in ANGLES:
                result[f'{body}-{pose}-{angle}'] = pose
            if clip['holds']:
                result[f'{body}-{pose}-wrist'] = 'grip'
        feet = {'attack': ('contact',), 'locomotion': ('plant-left', 'plant-right')}.get(
            clip['type'], (poses(clip)[0],))
        for pose in feet:
            result[f'{body}-{pose}-feet'] = pose
    return result


def references(clip):
    return poses(clip) + (['grip'] if clip['holds'] else [])


def limits(clip):
    return {**LIMITS, **clip.get('limits', {})}


def spans(items, key, label):
    need(isinstance(items, list), label + ': list ' + key)
    for item in items:
        need(item.get(key) in SIDES and number(item.get('from')) and number(item.get('to'))
             and 0 <= item['from'] < item['to'], f'{label}: give {key}, from and to in seconds')


def check_plan(name, clip, bodies):
    label = 'clip ' + name
    need(isinstance(clip, dict) and clip.get('type') in POSES, label + ': unknown type')
    from levels import both_bodies
    both_bodies(label, clip.get('bodies'), bodies, clip.get('single_body'))
    need(len({bodies[b]['skeleton'] for b in clip['bodies']}) == 1, label + ': bodies need one skeleton')
    spans(clip.get('planted'), 'foot', label)
    spans(clip.get('holds'), 'hand', label)
    need(clip['planted'] or text(clip.get('airborne')), label + ': declare planted feet or explain airborne')
    arms = clip.get('arms')
    need(isinstance(arms, list) and set(arms) <= set(SIDES) and len(arms) == len(set(arms)),
         label + ': list arms')
    need(arms or text(clip.get('no_arms')), label + ': list the arms that act or explain no_arms')
    need({h['hand'] for h in clip['holds']} <= set(arms), label + ': measure every holding arm')
    need(type(clip.get('loop')) is bool, label + ': say whether it loops')
    extra = clip.get('extra_poses', [])
    need(isinstance(extra, list) and all(text(p) for p in extra)
         and len(set(poses(clip))) == len(poses(clip)), label + ': repeated key pose')
    if clip['type'] == 'attack':
        need(clip.get('strike') in ('edge', 'face', 'point'), label + ': name the striking part')
        need(number(clip.get('hit_time')) and clip['hit_time'] > 0, label + ': give the game hit_time')
    changed = clip.get('limits', {})
    need(isinstance(changed, dict) and set(changed) <= set(LIMITS)
         and all(number(v) and v >= 0 for v in changed.values()), label + ': unknown limit')
    need(not changed or text(clip.get('limits_reason')), label + ': explain changed limits')


def unit(v, label):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    need((length > 1e-6).all(), 'Points coincide: ' + label)
    return v/length


def angle(a, b):
    return np.degrees(np.arccos(np.clip((a*b).sum(-1), -1, 1)))


def wrist(p, side):
    """Side bend towards the thumb is positive. Flex covers forward and back."""
    s = '_' + side
    forearm = unit(p['wrist'+s]-p['elbow'+s], 'forearm')
    hand = unit(p['hand'+s]-p['wrist'+s], 'hand')
    across = p['index'+s]-p['little'+s]
    across = unit(across-(across*hand).sum(-1, keepdims=True)*hand, 'knuckles')
    palm = np.cross(hand, across)
    bend = np.degrees(np.arcsin(np.clip(-(forearm*across).sum(-1), -1, 1)))
    flex = np.degrees(np.arctan2(np.abs((forearm*palm).sum(-1)), (forearm*hand).sum(-1)))
    return bend, flex, angle(forearm, hand)


def active(values):
    """Middle 80% of all the change in one joint."""
    total = np.concatenate([[0], np.cumsum(np.abs(np.diff(values)))])
    if total[-1] == 0:
        return 0, 0
    return int(np.searchsorted(total, total[-1]*.1)), int(np.searchsorted(total, total[-1]*.9))


def measure(trace, clip):
    lim = limits(clip)
    need(trace.get('units') == 'm' and trace.get('space') == 'world',
         'Trace world-space points in metres, with travel applied')
    need(trace.get('up') in ('Y', 'Z'), 'Name the up axis, Y or Z')
    times = np.asarray(trace['times'], float)
    need(times.ndim == 1 and len(times) > 2 and np.isfinite(times).all() and times[0] == 0
         and (np.diff(times) > 0).all(), 'Give increasing sample times from zero')
    need(np.diff(times).max() <= 1/TRACE_FPS+1e-6, f'Sample at {TRACE_FPS} fps or more')
    raw = trace['points']

    class Points(dict):
        def __missing__(self, key):
            need(key in raw, 'Trace is missing point ' + key)
            value = np.asarray(raw[key], float)
            need(value.shape == (len(times), 3) and np.isfinite(value).all(), 'Invalid point ' + key)
            self[key] = value
            return value
    p = Points()
    need(times[-1]+1e-6 >= max([s['to'] for s in clip['planted']+clip['holds']] +
                               [clip.get('hit_time', 0)]), 'Trace ends before the clip plan')
    result, failures = {}, []

    def record(name, value, limit, least=False):
        value = round(float(value), 3)
        result[name] = dict(value=value, limit=round(float(limit), 4))
        if (value < limit) if least else (value > limit):
            failures.append(name)

    def window(item):
        keep = (times >= item['from']-1e-6) & (times <= item['to']+1e-6)
        need(keep.sum() > 1, 'Too few samples in a planted or holding span')
        return keep

    for side in clip['arms']:
        bend, flex, whole = wrist(p, side)
        record(f'{side}_wrist_thumb_deg', max(bend.max(), 0), lim['wrist_thumb_deg'])
        record(f'{side}_wrist_little_deg', max(-bend.min(), 0), lim['wrist_little_deg'])
        record(f'{side}_wrist_flex_deg', flex.max(), lim['wrist_flex_deg'])
        s = '_' + side
        upper = unit(p['elbow'+s]-p['shoulder'+s], 'upper arm')
        joints = dict(shoulder=angle(upper, unit(p['neck']-p['hips'], 'torso')),
                      elbow=angle(upper, unit(p['wrist'+s]-p['elbow'+s], 'forearm')), wrist=whole)
        least = lim['joint_range_deg' if clip['type'] == 'attack' else 'idle_range_deg']
        periods = {}
        for joint, values in joints.items():
            record(f'{side}_{joint}_range_deg', np.ptp(values), least, least=True)
            periods[joint] = active(values)
        # Joints may lead and follow, but may not take separate turns.
        for a, b in (('shoulder', 'elbow'), ('elbow', 'wrist')):
            shared = min(periods[a][1], periods[b][1])-max(periods[a][0], periods[b][0])
            result[f'{side}_{a}_{b}_overlap'] = dict(value=int(shared), limit=1)
            if shared < 1:
                failures.append(f'{side}_{a}_{b}_overlap')

    for i, item in enumerate(clip['planted']):
        path = p['foot_'+item['foot']][window(item)]
        slide = np.linalg.norm(path[:, None]-path[None], axis=-1).max()*1000
        record(f'planted_{i}_{item["foot"]}_mm', slide, lim['foot_slide_mm'])
    for i, item in enumerate(clip['holds']):
        keep = window(item)
        gap = np.linalg.norm(p['palm_'+item['hand']][keep]-p['grip_'+item['hand']][keep], axis=-1)*1000
        record(f'hold_{i}_{item["hand"]}_mm', np.ptp(gap), lim['grip_drift_mm'])

    if clip['type'] == 'attack':
        contact = trace['events']['contact']
        need(number(contact) and 0 < contact < times[-1], 'Give the contact time in the trace events')
        record('contact_error_s', abs(contact-clip['hit_time']), lim['contact_s'])
        k = int(np.clip(np.abs(times-contact).argmin(), 1, len(times)-2))
        base, tip, target = p['weapon_base'][k], p['weapon_tip'][k], p['target'][k]
        axis = tip-base
        need(np.linalg.norm(axis) > 1e-6, 'Weapon base and tip coincide')
        t = np.clip((target-base) @ axis/(axis @ axis), 0, 1)
        record('target_gap_mm', np.linalg.norm(base+t*axis-target)*1000, lim['target_mm'])
        axis = axis/np.linalg.norm(axis)
        before, after = p['weapon_base'][k-1], p['weapon_base'][k+1]
        start = before+t*(p['weapon_tip'][k-1]-before)
        travel = after+t*(p['weapon_tip'][k+1]-after)-start
        need(np.linalg.norm(travel) > 1e-6, 'The weapon is not moving at contact')
        if clip['strike'] == 'point':
            face = axis
        else:
            face = p['weapon_strike'][k]-base
            face = face-(face @ axis)*axis
            travel = travel-(travel @ axis)*axis
        record('strike_deg', angle(unit(face, 'striking part'), unit(travel, 'strike travel')),
               lim['strike_deg'])
    if clip['loop']:
        travel = (p['hips'][-1]-p['hips'][0])*(np.arange(3) != {'Y': 1, 'Z': 2}[trace['up']])
        ends = [np.linalg.norm(p[k][-1]-travel-p[k][0]) for k in sorted(raw) if k != 'target']
        record('loop_gap_mm', max(ends)*1000, lim['loop_mm'])
    return dict(samples=len(times), duration_s=round(float(times[-1]), 4),
                measurements=result, failures=failures)


def report(trace, clip):
    return dict(version=1, trace=sha(trace), clip=clip,
                **measure(json.loads(trace.read_text('utf8')), clip))


def check(root, stage, name, clip, row, hashes, scope):
    """Clip evidence at grey and textured. The caller checks stills and the blind review."""
    label = f'{stage}/{name}'
    need(set(row['motion']) == set(clip['bodies']), label + ': measure every body')
    for body, item in row['motion'].items():
        where = f'{label}/{body}'
        path, saved = local(root, item['trace']), local(root, item['report'])
        trace = json.loads(path.read_text('utf8'))
        need(trace['clip'] == name and trace['body'] == body and trace['revision'] == row['revision'],
             where + ': stale or wrong trace')
        need(trace['body_sha256'] == sha(local(root, scope['bodies'][body]['file'])),
             where + ': traced on a different body')
        need(stage != 'textured' or trace['source'] == 'engine',
             where + ': trace the finished clip in the game engine')
        current = report(path, clip)
        need(json.loads(saved.read_text('utf8')) == current, where + ': stale motion report')
        need(not current['failures'], where + ': ' + ', '.join(current['failures']))
        hashes.extend([sha(path), sha(saved)])
        play = item['playback']
        need(text(play.get('normal_speed')) and text(play.get('slow')),
             where + ': record what normal and slow playback show')
        hashes.append(sha(local(root, play['file'])))
    review = row['motion_review']
    need(review['revision'] == row['revision'] and review['verdict'] == 'PASS'
         and review['blockers'] == [] and text(review['reviewer']), label + ': unresolved motion review')
    for note in NOTES:
        need(text(review['notes'].get(note)), label + ': describe ' + note)
    hashes.append(sha(local(root, review['report'])))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('project', type=Path)
    cli.add_argument('clip')
    cli.add_argument('trace', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    try:
        plan = json.loads((args.project/'scope.json').read_text('utf8'))
        clip = plan['clips'][args.clip]
        check_plan(args.clip, clip, plan['bodies'])
        result = report(args.trace, clip)
        with args.output.open('x', encoding='utf8') as out:
            json.dump(result, out, indent=2)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        cli.error(f'BLOCKED: {exc}')
    for name, item in result['measurements'].items():
        print(('REPAIR ' if name in result['failures'] else 'ok     ')+f'{name}: {item["value"]} (limit {item["limit"]})')
    if result['failures']:
        cli.exit(1, 'REPAIR: ' + ', '.join(result['failures']) + '\n')


if __name__ == '__main__':
    main()
