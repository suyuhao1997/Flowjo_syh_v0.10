"""Local FlowJo WSP / GatingML gate audit. Accept explicit inputs only."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path
from importlib.metadata import version
from lxml import etree as ET


def sha(path):
    with path.open('rb') as h:
        return hashlib.file_digest(h, 'sha256').hexdigest()


def parse(path):
    tree = ET.parse(str(path), ET.XMLParser(resolve_entities=False, no_network=True))
    if tree.docinfo.doctype:
        raise ValueError('Use an XML file without a DTD')
    return tree


def inventory(tree):
    nodes = tree.findall('SampleList/Sample/SampleNode')
    samples = {s.get('sampleID'): s.get('name') for s in nodes}
    if not samples or len(samples) != len(nodes) or len(set(samples.values())) != len(nodes):
        raise ValueError('Missing or duplicate workspace sample IDs or names')
    groups = {}
    for g in tree.findall('Groups/GroupNode'):
        label = g.get('name')
        if label in groups:
            raise ValueError('Duplicate group name: ' + label)
        groups[label] = [samples[ref.get('sampleID')] for ref in g.findall('Group/SampleRefs/SampleRef')]
    layouts = [l.get('name') for l in tree.findall('LayoutEditor/Layout')]
    return dict(groups=groups, layouts=layouts, samples=list(samples.values()))


def report(args):
    xml = args.wsp or args.gatingml
    tree = parse(xml)
    view = inventory(tree) if args.wsp else {}
    if args.list:
        if not args.wsp:
            raise ValueError('--list requires --wsp')
        print(json.dumps(view, ensure_ascii=False, indent=2))
        return
    import flowkit as fk
    import flowio
    import pandas as pd
    if not args.fcs or not args.out or bool(args.wsp) != bool(args.group):
        raise ValueError('Supply --fcs, --out and, only for WSP, --group')
    if args.out.exists():
        raise FileExistsError('Choose a new output directory')
    ids = {}
    for f in args.fcs:
        meta = flowio.FlowData(str(f), only_text=True)
        name = f.name if args.filename_as_id else (meta.text.get('fil') or f.name)
        if name in ids or f.resolve() in ids.values() or not meta.event_count:
            raise ValueError(f'Duplicate ID/file or empty sample: {name}')
        ids[name] = f.resolve()
    if args.wsp:
        members = view['groups'].get(args.group, [])
        if not members or len(set(members)) != len(members) or set(members) != set(ids):
            raise ValueError(f'Group mismatch. Missing {set(members)-set(ids)}. Extra {set(ids)-set(members)}')
    output = []
    inputs = []
    for name, path in ids.items():
        sample = fk.Sample(str(path), sample_id=name, use_flowjo_labels=bool(args.wsp))
        if args.wsp:
            session = fk.Workspace(str(xml), fcs_samples=[sample],
                                   find_fcs_files_from_wsp=False, load_missing_file_data=True)
        else:
            session = fk.Session(fk.parse_gating_xml(str(xml)), fcs_samples=[sample])
        session.analyze_samples(sample_id=name, use_mp=False, cache_events=False)
        if args.wsp:
            df = session.get_analysis_report(group_name=args.group)
        else:
            df = session.get_analysis_report()
        rows = df.loc[df['sample_id'] == name]
        if rows.empty:
            raise ValueError(f'No populations for {name}')
        lut = {('root',): int(sample.event_count)}
        for row in rows.itertuples(index=False):
            p = tuple(row.gate_path)
            if pd.notna(row.quadrant_parent):
                p += (row.quadrant_parent,)
            p += (row.gate_name,)
            if p in lut:
                raise ValueError(f'Ambiguous population {p}')
            lut[p] = int(row.count)
        for p, count in lut.items():
            if len(p) == 1:
                continue
            parent = lut[p[:-1]]
            if not 0 <= count <= parent <= sample.event_count:
                raise ValueError(f'Invalid count {name} {p}')
            output.append([name, json.dumps(p, ensure_ascii=False), p[-1], count, parent,
                           int(sample.event_count), 100*count/parent if parent else '',
                           100*count/sample.event_count])
        inputs.append({'file': path.name, 'id': name, 'sha256': sha(path), 'events': int(sample.event_count)})
        print(f'{name}: {len(lut)-1} populations', flush=True)
        del df, rows, session, sample
    args.out.mkdir(parents=True, exist_ok=False)
    with (args.out/'gates.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['sample','population_path','gate','count','parent_count','events','percent_parent','percent_all'])
        w.writerows(output)
    manifest = {'definition': xml.name, 'sha256': sha(xml), 'group': args.group,
                'inputs': inputs, 'filename_as_id': args.filename_as_id,
                'packages': {k: version(k) for k in ('flowkit','flowio','pandas','numpy')}}
    (args.out/'provenance.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), 'utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--wsp', type=Path)
    source.add_argument('--gatingml', type=Path)
    parser.add_argument('--group')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--filename-as-id', action='store_true')
    parser.add_argument('--fcs', nargs='+', type=Path)
    parser.add_argument('--out', type=Path)
    report(parser.parse_args())


