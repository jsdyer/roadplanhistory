"""Check structural integrity on every offline build."""
from collections import Counter
from datetime import date
from pathlib import Path
import json
import re


def validate(data):
    items = data['projects']
    if not items or data['start'] not in items or any(k not in items for k in data['shortcuts']):
        raise ValueError('Invalid default project')
    for key,item in items.items():
        if (not re.fullmatch('[a-z0-9-]+',key) or not all(item[f].strip() for f in ('name','route','county'))
                or any(k not in items for k in item.get('related',[]))):
            raise ValueError('Invalid route or cross-reference')
    editions=set()
    for source in data['sources']:
        year=source['edition']
        if (year in editions or type(year)!=int or not 1900<=year<=2100 or
                not re.fullmatch('https://novascotia[.]ca/tran/highways/5yearplan/[-a-zA-Z0-9]+[.]pdf',source['url'])):
            raise ValueError('Bad or duplicate plan')
        date.fromisoformat(source['retrieved'])
        editions.add(year)
    if len(editions)<2:
        raise ValueError('Two editions required')
    if data['retrieved']!=min(s['retrieved'] for s in data['sources']) or data['listings']!=len(data['rows']):
        raise ValueError('Inconsistent archive metadata')
    seen=set()
    locations=set()
    for key,edition,fy,pn,index,status in data['rows']:
        if (key not in items or edition not in editions or type(fy)!=int
                or not edition-1<=fy<=edition+4 or bool(status)!=(fy<edition)
                or status not in ('','Started','Carried Forward','Completed','Section Completed','Moved Out')
                or not all(type(i)==int and i>0 for i in (pn,index))
                or (key,edition,fy) in seen or (edition,pn,index) in locations):
            raise ValueError('Inconsistent or duplicate plan row')
        seen.add((key,edition,fy))
        locations.add((edition,pn,index))
    if {r[0] for r in seen}!=items.keys() or {r[1] for r in seen}!=editions:
        raise ValueError('Empty edition or unmatched project')


def check(root):
    data=json.loads((root/'web/plans.json').read_text())
    validate(data)
    config=json.loads((root/'plans.json').read_text())
    if any(data[field]!=config[field] for field in ('projects','start','shortcuts')):
        raise ValueError('Rebuild project index')
    if [{key:s[key] for key in ('edition','url','retrieved')} for s in config['sources']]!=data['sources']:
        raise ValueError('Rebuild plan sources')
    totals=Counter((ed,fy,p) for key,ed,fy,p,ix,s in data['rows'])
    expected={(s['edition'],fy,int(pg)):n for s in config['sources'] for pg,(fy,n) in s['pages'].items()}
    if totals!=expected:
        raise ValueError('Page counts differ from the reviewed edition')
