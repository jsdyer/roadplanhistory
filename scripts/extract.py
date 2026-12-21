"""Rebuild the dated project index after manually reviewing each plan's tables.

PyMuPDF is needed only to review/import PDFs. Runtime, CI and site build are offline.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
STATUS = {'Completed', 'Section Completed', 'Started', 'Carried Forward', 'Moved Out'}


def project_key(text, patterns):
    keys = [key for key, pattern in patterns.items() if re.search(pattern, text, re.I)]
    if len(keys) != 1:
        raise ValueError(f"Review uncertain match {keys} for {text}")
    return keys[0]


def page_rows(page, year, reported, statuses=STATUS):
    """Extract using type-column anchors, horizontal rules and column positions.

    In 2025 columns align on the last line of the project name. In the other
    four editions the first line aligns. Always use the rule below a row to
    guard against accidentally including a second project's description.
    """
    lines = [(line['bbox'][0], line['bbox'][1],
              ' '.join(''.join(s['text'] for s in line['spans']).split()).replace('\xad', ''))
             for block in page.get_text('dict', flags=0)['blocks'] for line in block['lines']]
    lines = sorted([line for line in lines if line[2]], key=lambda t: (t[1],t[0]))
    rules = sorted({d['rect'].y0 for d in page.get_drawings()
                    if d['rect'].height == 0 and d['rect'].width > 160})
    anchors = [(x,y) for x,y,t in lines if re.match(r'^10[01] Series Expansion', t)]
    for x,y in anchors:
        lo = max([v for v in rules if v<y] or [0]) if year==2025 else y-2
        hi = min([v for v in rules if v>y] or [y+31])
        row = [(a,t) for a,b,t in lines if lo<=b<hi and b<746]
        names = [t for a,t in row if a<90]
        counties = [t for a,b,t in lines if x-95<a<x-5 and abs(b-y)<1.8 and t[0].isalpha()]
        status = ' '.join(t for a,t in row if a>x+95) if reported else ''
        if not names or len(counties)!=1 or (reported and status not in statuses):
            raise ValueError(f"Unexpected row on PDF page {page.number+1} at {y}: {row}")
        yield ' '.join(names), counties[0], status


def load_source(spec, folder):
    path = folder / spec['file']
    if not path.exists():
        req = Request(spec['url'], headers={'User-Agent':'CoolCode Road Plan History (+https://coolcode.ca/)'})
        with urlopen(req, timeout=60) as response:
            raw = response.read(32_000_000)
    else:
        raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=spec['sha256']:
        raise ValueError(f"Source changed for {spec['file']}. Review this edition first.")
    path.write_bytes(raw)
    return raw


def collect(config, folder):
    import fitz
    out=[]
    for spec in config['sources']:
        year = spec['edition']
        found = Counter()
        with fitz.open(stream=load_source(spec,folder),filetype='pdf') as doc:
            for pn,page in enumerate(doc,1):
                if 'Series Expansion' not in page.get_text():
                    continue
                fiscal = spec['pages'][str(pn)][0]
                for ordinal, (name,county,status) in enumerate(page_rows(page,year, fiscal<year),1):
                    key = project_key(name,config['patterns'])
                    found[str(pn)]+=1
                    if county!=config['projects'][key]['county']:
                        raise ValueError(f"Check county for {name}, {county}")
                    out.append([key,year,fiscal,pn,ordinal,status])
        if dict(found)!={p:n for p,(_,n) in spec['pages'].items()}:
            raise ValueError(f'Check row totals for {year}: {found}')
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path,help='Source PDFs outside the repository')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    config=json.loads((ROOT/'plans.json').read_text())
    data={k:v for k,v in config.items() if k not in ('patterns','sources')}
    data['sources']=[{k:v for k,v in item.items() if k in ('edition','url','retrieved')} for item in config['sources']]
    data['rows']=collect(config,args.cache)
    data['retrieved']=min(s['retrieved'] for s in data['sources'])
    data['listings']=len(data['rows'])
    from validate import validate
    validate(data)
    dest=ROOT/'web'/'plans.json'
    if args.check:
        if json.loads(dest.read_text())!=data:
            raise SystemExit("Index differs from the reviewed plans")
    else:
        stage=dest.with_suffix('.tmp')
        stage.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
        stage.replace(dest)
    print('Verified',len(data['rows']),'listings across',len(data['sources']),'plans')


if __name__=='__main__':
    main()
