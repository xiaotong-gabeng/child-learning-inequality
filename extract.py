"""Extract published percentages from two specific Nepal MICS PDFs."""
import argparse
import csv
import hashlib
import io
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / 'docs' / 'estimates.csv'
SOURCES = {
    '2019': ('2019.pdf',
             'https://www.unicef.org/nepal/media/11081/file/Nepal%20MICS%202019%20Final%20Report.pdf',
             'a1387dd3e38e4a888f3fbbd49edd99948f7e4fdbe045773e8a00e0d91fb7eb57'),
    '2024-25': ('new.pdf',
                'https://www.unicef.org/nepal/media/28566/file/Final_Nepal%20Multiple%20Indicator%20Cluster%20Survey%202024-25.pdf.pdf',
                'f01d5f5fe2ad7d06d264a81cdc16fb64fba8aea022d62cc6399c46f583b0de4d')
}
# Physical PDF pages, starting at 1. Order follows national, area and wealth rows.
PAGES = {('2019', 'Reading'): [376]*3 + [379]*5,
         ('2019', 'Numeracy'): [380]*3 + [383]*5,
         ('2024-25', 'Reading'): [245]*3 + [248] + [249]*4,
         ('2024-25', 'Numeracy'): [250]*3 + [253]*5}
GROUPS = ['National', 'Urban', 'Rural', 'Poorest', 'Second', 'Middle', 'Fourth', 'Richest']
SEXES = ['Boys', 'Girls', 'All']


def parse(text, wave, skill, page, group):
    # The national area rows precede province-specific urban and rural rows.
    label = r'Total1(?:,4)?' if group == 'National' else group
    match = re.search(r'^[ \t]*' + label + r'[ \t]+(.+)$', text, re.M)
    if not match:
        raise ValueError((page, group))
    fields = match[1].split()
    reading = skill == 'Reading'
    stride = 5 if reading else 6
    expected = stride * 3 + 1 + int(reading and wave == '2019')
    if len(fields) != expected:
        raise ValueError((page, group, fields))
    for i, sex in enumerate(SEXES):
        pos = stride * (i+1) - 2
        pct = fields[pos]
        count = int(fields[-1 if i == 2 else pos+1].replace(',', ''))
        if not re.fullmatch(r'\d+\.\d', pct) or float(pct) > 100 or count < 1:
            raise ValueError((page, group, pct, count))
        yield [wave, skill, group, sex, pct, count, 'LN.4.1' if reading else 'LN.4.2', page]


def extract(folder, download):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['wave', 'skill', 'group', 'sex', 'percent', 'reported_count', 'table', 'pdf_page'])
    for wave, (name, url, digest) in SOURCES.items():
        path = folder / name
        if download:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=120) as response:
                path.write_bytes(response.read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected PDF for {wave}. Review its layout before updating the hash.')
        for skill in ('Reading', 'Numeracy'):
            pages = PAGES[wave, skill]
            text = subprocess.check_output(['pdftotext', '-layout', '-enc', 'UTF-8',
                                            '-f', str(min(pages)), '-l', str(max(pages)), str(path), '-'])
            chunks = text.decode('utf8').split('\f')
            for page, group in zip(pages, GROUPS, strict=True):
                writer.writerows(parse(chunks[page-min(pages)], wave, skill, page, group))
    return buf.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir', type=Path, help='Use local 2019.pdf and new.pdf')
    parser.add_argument('--check', action='store_true', help='Verify snapshot without overwriting')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        result = extract(args.pdf_dir or Path(tmp), args.pdf_dir is None)
    if args.check:
        if OUT.read_text(encoding='utf8') != result:
            raise SystemExit('Mismatch with archived CSV')
        print('PDFs match the published snapshot')
    else:
        OUT.write_text(result, encoding='utf8', newline='\n')
