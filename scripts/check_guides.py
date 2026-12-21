"""Optional source review. Check the guides against PDFs without replacing the archive."""
import json
from pathlib import Path
import re
import sys

from extract import collect, load_source, page_rows, ROOT, STATUS
from project_guides import ARCHIVE, LATEST, SUPPLEMENT

SOURCE = {
    'file': 'highway-plan-2027-28.pdf', 'url': LATEST,
    'sha256': 'cea41df964f342f1a2e14dd893c6b3bd3143aea2b89bcc98aaf39fd7b0f65435',
}
# PDF page -> fiscal year for all expansion rows in this edition.
PAGES = {7: 2027, 22: 2028, 23: 2028, 25: 2029, 28: 2030, 31: 2031, 34: 2026, 35: 2026}


def verify(folder):
    import fitz
    folder.mkdir(exist_ok=True, parents=True)
    config = json.loads((ROOT / 'plans.json').read_text())
    config['sources'] = [s for s in config['sources'] if s['edition'] in ARCHIVE]
    data = json.loads((ROOT / 'web/plans.json').read_text())
    archived = collect(config, folder)
    if sorted(archived) != sorted(r for r in data['rows'] if r[1] in ARCHIVE):
        raise ValueError('Recheck archived major construction entries')
    found = {key: [] for key in SUPPLEMENT}
    with fitz.open(stream=load_source(SOURCE, folder), filetype='pdf') as plan:
        for n, page in enumerate(plan, 1):
            if 'Series Expansion' not in page.get_text():
                continue
            year = PAGES[n]
            rows = page_rows(page, 2027, year == 2026, STATUS | {'Ongoing'})
            for i, (name, county, status) in enumerate(rows, 1):
                for key in found:
                    if re.search(config['patterns'][key], name, re.I):
                        if config['projects'][key]['county'] != county:
                            raise ValueError(f'Check {key} county on PDF page {n}')
                        found[key].append((year, n, i, status))
    for key, values in found.items():
        if sorted(values) != sorted(SUPPLEMENT[key]):
            raise ValueError(f'Review 2027–28 entries for {key}: {values}')
    print(f'Checked {len(archived)} archived entries and {sum(map(len, found.values()))} supplemental rows.')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
