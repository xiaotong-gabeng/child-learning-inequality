"""Compute decomposable contrasts using the published tenths of a percent."""
import csv
import json
from decimal import Decimal
from itertools import product
from pathlib import Path
from extract import GROUPS, SEXES, PAGES, OUT

DOCS = OUT.parent
WAVES = ['2019', '2024-25']
SKILLS = ['Numeracy', 'Reading']


def validate(rows):
    index = {}
    for r in rows:
        w, s, g, sex = key = tuple(r[k] for k in ('wave', 'skill', 'group', 'sex'))
        p = Decimal(r['percent'])
        if key in index or not 0 <= p <= 100 or int(r['reported_count']) <= 0:
            raise ValueError(key)
        if int(r['pdf_page']) != PAGES[w, s][GROUPS.index(g)] or r['table'] != (
                'LN.4.1' if s == 'Reading' else 'LN.4.2'):
            raise ValueError(key)
        index[key] = p
    if set(index) != set(product(WAVES, SKILLS, GROUPS, SEXES)):
        raise ValueError('Incomplete or unexpected cells')
    for w, s, g in product(WAVES, SKILLS, GROUPS):
        a, b, total = [index[w, s, g, sex] for sex in SEXES]
        if not min(a, b) <= total <= max(a, b):
            raise ValueError((w, s, g))
    return index


def compute(index):
    results = {}
    for skill, sex in product(SKILLS, SEXES):
        def pair(group, category=sex):
            return [index[wave, skill, group, category] for wave in WAVES]

        def difference(a, b):
            return [x-y for x, y in zip(a, b)]

        def record(values):
            return [float(v) for v in (*values, values[1]-values[0])]

        levels = {g: record(pair(g)) for g in GROUPS}
        quintiles = [pair(g) for g in GROUPS[3:]]
        gaps = {
            'Richest minus poorest': record(difference(pair('Richest'), pair('Poorest'))),
            'Urban minus rural': record(difference(pair('Urban'), pair('Rural'))),
            'Wealth range': record([max(v)-min(v) for v in zip(*quintiles)])
        }
        if sex == 'All':
            gaps['Girls minus boys'] = record(difference(pair('National', 'Girls'),
                                                          pair('National', 'Boys')))
        results.setdefault(skill, {})[sex] = {'levels': levels, 'gaps': gaps}
    return results


def load():
    with OUT.open(encoding='utf8') as f:
        return compute(validate(csv.DictReader(f)))


def generate():
    results = load()
    (DOCS / 'analysis.json').write_text(json.dumps(results, indent=2)+'\n', encoding='utf8', newline='\n')
    with (DOCS / 'gaps.csv').open('w', encoding='utf8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['skill', 'sex', 'contrast', '2019_pp', '2024-25_pp', 'change_pp'])
        for skill, sex in product(SKILLS, SEXES):
            for name, values in results[skill][sex]['gaps'].items():
                writer.writerow([skill, sex, name, *values])


if __name__ == '__main__':
    generate()
