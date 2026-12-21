"""Four reviewed readings of Nova Scotia's major construction tables.

The explorer keeps its five-edition historical series. The newer plan repeats
some statuses for the same project and year. Keep the printed rows separate.
"""
from dataclasses import dataclass
from html import escape as h
from pathlib import Path
from string import Template

ARCHIVE = range(2023, 2027)
LATEST = 'https://novascotia.ca/tran/highways/5yearplan/highway-plan-2027-28.pdf'
# Hand-checked 21 December 2026. PDF SHA-256 in check_guides.py. These are the 2027–28
# edition's entries for the four projects only. Each tuple has the fiscal start,
# physical PDF page, row among expansion entries on that page and status.
SUPPLEMENT = {
    'argyle': [(2028, 22, 4, ''), (2029, 25, 3, ''), (2030, 28, 3, ''), (2031, 31, 2, '')],
    'sackville': [],
    'tancook': [(2026, 35, 2, 'Completed'), (2026, 35, 8, 'Section Completed')],
    'falmouth': [(2026, 34, 2, 'Ongoing'), (2027, 7, 2, ''), (2028, 22, 2, ''),
                 (2029, 25, 1, ''), (2030, 28, 1, '')],
}


@dataclass(frozen=True)
class Guide:
    slug: str
    title: str
    answer: str
    question: str
    evidence: str
    context: str
    # Key facts in the text must be reviewed if the underlying rows change.
    checks: tuple


GUIDES = {
    'argyle': Guide(
        'highway-103-argyle-interchange', 'Highway 103 Argyle interchange schedule',
        'The first listed year for exits 32 and 32A shifted from 2025–26 to 2028–29. '
        'The 2027–28 plan retains that year and lists work through 2031–32.',
        'What moved by three years?',
        'The province labelled the 2025–26 entry “Moved Out”. Find 2026–27 and 2027–28 '
        'in the 2025–26 edition. Both years disappear from the next schedule. '
        'The first year that stays on both lists is 2028–29.',
        'The 2027–28 plan retains 2028–29, 2029–30 and 2030–31. Its fifth year, 2031–32, '
        'lay outside the preceding plan. That extra listing alone tells us nothing about '
        'a delay. The tables give no opening date or reason for the earlier change.',
        ((2025, 2025, ''), (2026, 2025, 'Moved Out'), (2026, 2028, ''), (2027, 2028, ''))),
    'sackville': Guide(
        'highway-107-burnside-connector', 'Highway 107 Burnside Connector opening',
        'Nova Scotia announced a December 20, 2024 opening for the Sackville–Bedford–Burnside '
        'Connector. The next highway plan marked the project “Completed” for 2024–25.',
        'Why does completion appear in a 2025 plan?',
        'The 2025–26 edition looks back at 2024–25 on PDF page 36. December 2024 falls in that '
        'fiscal year. In the two preceding plans the reports say “Section Completed”, which covers only part of the work.',
        'The <a href="https://news.novascotia.ca/en/2024/12/20/new-highway-connects-sackville-bedford-burnside">'
        'opening announcement</a> identifies the nine-kilometre link between Highway 102 at Exit 4C and Highway 118. '
        'The separate <a href="$latest#page=7">2027–28 entry for Burnside to Lake Loon</a> '
        'covers twinning farther along Highway 107. <a href="../../#project=lake-loon">Compare that section</a>.',
        ((2023, 2022, 'Section Completed'), (2024, 2023, 'Section Completed'), (2025, 2024, 'Completed'))),
    'tancook': Guide(
        'tancook-ferry-infrastructure', 'Tancook ferry infrastructure timeline',
        'The 2027–28 plan gives two statuses for Tancook’s 2026–27 infrastructure work. '
        'Page 35 says “Completed” in row 2 and “Section Completed” in row 8.',
        'Can either row tell you when cars can board?',
        'Both rows use the same project description and county. The table gives no phase names '
        'to explain the difference. The plan also lists Tancook under '
        '<a href="$latest#page=6">“Completed” on page 6</a>, where it describes milestones reached in 2026. None of these entries gives a first sailing date.',
        'On November 27, 2026, the province <a href="https://news.novascotia.ca/en/2026/11/27/new-tancook-ferry-named">'
        'named the 18-car ferry Tancook Endeavour</a>. Its announcement described the Big Tancook Island–Blandford '
        'route and anticipated service after sea trials and training. '
        'Check <a href="https://novascotia.ca/tran/hottopics/ferries.asp">provincial ferry schedules</a> before travelling.',
        ((2024, 2023, 'Carried Forward'), (2025, 2024, 'Started'), (2026, 2025, 'Section Completed'),
         (2027, 2026, 'Completed'), (2027, 2026, 'Section Completed'))),
    'falmouth': Guide(
        'highway-101-three-mile-plains-falmouth', 'Highway 101 from Three Mile Plains to Falmouth',
        'Nova Scotia reported the aboiteau and dyke upgrades as “Ongoing” for 2026–27. '
        'The 2027–28 plan lists this work through 2030–31.',
        'Why does the same corridor keep appearing?',
        'The forward tables name twinning in 2023–24 and 2024–25. The 2025–26 edition adds the '
        'aboiteau and dyke work. In the 2026–27 and 2027–28 plans, the forward entries name just '
        'those upgrades. Counting these listings as repeated delays to a single contract would mix different scopes.',
        'An aboiteau controls water through a dyke. On April 2, 2026, Nova Scotia '
        '<a href="https://news.novascotia.ca/en/2026/04/02/province-receives-approval-avon-river-aboiteau-construction">'
        'announced federal approval</a> for the Avon River replacement. The Windsor work includes two highway '
        'bridges. That helps explain why the water-control structure figures in a road plan.',
        ((2024, 2024, ''), (2025, 2025, ''), (2026, 2026, ''), (2027, 2026, 'Ongoing'), (2027, 2030, ''))),
}

TEMPLATE = Template(Path(__file__).with_name('project_guide.html').read_text(encoding='utf-8'))


def fiscal(year):
    return f'{year}–{str(year + 1)[-2:]}'


def project_rows(data, key):
    years = {s['edition'] for s in data['sources']}
    if not set(ARCHIVE) <= years or max(years) != max(ARCHIVE):
        raise ValueError('Review the project guides against the new edition')
    rows = [(e, y, p, n, s) for k, e, y, p, n, s in data['rows'] if k == key and e in ARCHIVE]
    rows.extend((2027, *record) for record in SUPPLEMENT[key])
    if not set(GUIDES[key].checks) <= {(e, y, s) for e, y, p, n, s in rows}:
        raise ValueError(f'Review the timeline for {key}')
    return sorted(rows, key=lambda r: (-r[0], r[1], r[3]))


def timeline(data, key):
    rows = project_rows(data, key)
    urls = {s['edition']: s['url'] for s in data['sources']}
    urls[2027] = LATEST
    editions = []
    for edition in sorted({r[0] for r in rows}, reverse=True):
        reports, plans = [], []
        for ed, year, page, ordinal, status in rows:
            if ed != edition:
                continue
            label = f'{fiscal(year)} · {status}' if status else fiscal(year)
            anchor = (f'<a href="{h(urls[ed])}#page={page}">{h(label)}'
                      f'<small>p. {page} · row {ordinal}</small></a>')
            (reports if status else plans).append(anchor)
        items = []
        for group, heading, entries in [('reports', 'Reported for the previous year', reports),
                                        ('plans', 'Listed for construction', plans)]:
            if entries:
                items.append(f'<div class="{group}"><h4>{heading}</h4><div>{"".join(entries)}</div></div>')
        editions.append(f'<li><h3>{fiscal(edition)} plan</h3>{"".join(items)}</li>')
    return ''.join(editions)


def generate(stage, home, data):
    marker = '<!-- project-guides -->'
    if home.count(marker) != 1:
        raise ValueError('Missing project guide links')
    links = []
    for key, guide in GUIDES.items():
        folder = stage / 'projects' / guide.slug
        folder.mkdir(parents=True)
        county = data['projects'][key]['county']
        others = ''.join(f'<a href="../{g.slug}/">{h(g.title)}</a>' for k, g in GUIDES.items() if k != key)
        answer = h(guide.answer)
        page = TEMPLATE.substitute(
            title=h(guide.title), answer=answer, slug=guide.slug, county=h(county), key=key,
            question=h(guide.question), evidence=guide.evidence.replace('$latest', LATEST),
            context=guide.context.replace('$latest', LATEST), timeline=timeline(data, key),
            archive_date=h(data['retrieved']), others=others)
        (folder / 'index.html').write_text(page, encoding='utf-8')
        links.append(f'<a data-guide="{key}" href="./projects/{guide.slug}/">{h(guide.title)}</a>')
    return home.replace(marker, ''.join(links))
