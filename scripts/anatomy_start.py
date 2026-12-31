"""Check recorded humanoid sources and matched comparison evidence. No visual inference."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def need(condition, message):
    if not condition:
        raise ValueError(message)


def text(record, field, label):
    value = record.get(field)
    need(isinstance(value, str) and value.strip(), label + ': missing ' + field)
    return value.strip()


def decision(record, label):
    need(isinstance(record, dict), label + ': record an anatomical starting point')
    text(record, 'control', label)
    route = text(record, 'route', label)
    if route == 'direct':
        reason = text(record, 'exception', label)
        text(record, 'reason', label)
        if reason == 'opt-out':
            text(record, 'instruction', label)
            need(record.get('explicit_no_base') is True, label + ': confirm an explicit no-base instruction')
        else:
            need(reason in ('unavailable', 'rights', 'incompatible'),
                 label + ': a fresh build alone does not justify skipping a neutral base')
            text(record, 'checked', label)
            need(record.get('suitable_available') is False,
                 label + ': use the available suitable neutral base')
        return
    need(route in ('neutral', 'repair'), label + ': unknown route')
    for field in ('source', 'version', 'object', 'allowed_use'):
        text(record, field, label)
    need(re.fullmatch('[0-9a-f]{64}', text(record, 'sha256', label)), label + ': invalid source SHA-256')
    if route == 'neutral':
        need(record.get('verified_neutral') is True, label + ': verify the untouched anatomical source')
    else:
        text(record, 'repair_scope', label)
        need(record.get('rebuild') is False, label + ': a repair cannot supply a fresh sculpt')


def check_plan(plan):
    starts = plan.get('anatomy', {})
    need(isinstance(starts, dict), 'Map anatomy by subject')
    subjects = plan['subjects']
    pairs = plan.get('pose_pairs', {})
    need(isinstance(pairs, dict), 'Map equipped subjects to their bases')
    bases = set(pairs.values()) - set(plan.get('creatures', []))
    for name in starts:
        need(name in subjects, 'Unknown anatomy subject ' + name)
        parts = starts[name]
        need(isinstance(parts, dict) and parts and set(parts) <= {'head', 'body'},
             name + ': declare head and/or body')
        for region, record in parts.items():
            decision(record, name + '/' + region)
    need(bases <= set(subjects), 'Unknown humanoid base subject')
    for name, views in subjects.items():
        if name in pairs or name in plan.get('creatures', []):
            continue
        required = {'head', 'body'} if name in bases else set()
        if views == 'sheet' and not plan.get('fits', {}).get(name):
            parts = {part.strip().lower() for part in plan['components'][name]}
            if parts & {'head', 'face', 'facial'}:
                required.add('head')
            if 'body' in parts:
                required.add('body')
        need(required <= set(starts.get(name, {})), name + ': missing anatomy decision for ' +
             ', '.join(sorted(required - set(starts.get(name, {})))))


def check_review(root, plan, subject, row, stage, hashes):
    starts = plan.get('anatomy', {}).get(subject)
    if not starts or stage not in ('grey', 'textured'):
        return
    reviews = row.get('anatomy_review', {})
    need(isinstance(reviews, dict) and set(reviews) == set(starts),
         subject + ': incomplete anatomy review')
    from PIL import Image
    for region, source in sorted(starts.items()):
        label = stage + '/' + subject + '/' + region
        item = reviews[region]
        need(isinstance(item, dict) and item.get('verdict') == 'PASS',
             label + ': unresolved anatomy')
        text(item, 'working_object', label)
        text(item, 'findings', label)
        if source['route'] != 'direct':
            need(item.get('source_sha256') == source['sha256'], label + ': source changed')
        need(item.get('regression') is False, label + ': unresolved regression')
        path = (root / text(item, 'comparison', label)).resolve()
        need(root.resolve() in path.parents and path.is_file(), label + ': missing local comparison')
        with Image.open(path) as image:
            need(image.format == 'PNG', label + ': use a PNG comparison')
            image.load()
        hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description='Check a base before fitting equipment within grey')
    parser.add_argument('project', type=Path)
    parser.add_argument('subject')
    args = parser.parse_args()
    try:
        root = args.project
        plan = json.loads((root / 'scope.json').read_text('utf8'))
        check_plan(plan)
        need(args.subject in plan.get('anatomy', {}), 'Choose an anatomy subject')
        grey = json.loads((root / 'grey.json').read_text('utf8'))
        need(grey['parent'] == (root / 'reference.approved').read_text('ascii').strip(),
             'Stale reference for anatomy comparison')
        check_review(root, plan, args.subject, grey['subjects'][args.subject], 'grey', [])
    except (KeyError, TypeError, ValueError, AttributeError, OSError) as exc:
        parser.error(f'BLOCKED: {exc}')
    print('Anatomy records complete. Full grey review still required.')


if __name__ == '__main__':
    main()
