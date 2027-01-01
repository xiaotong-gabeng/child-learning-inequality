"""Draw a standalone SVG for the repository front page."""
from analyze import DOCS, load


def chart():
    data = load()
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="414" viewBox="0 0 940 414" role="img">',
           '<title>Nepal, 2024–25. Share of children aged 7–14 demonstrating each skill by wealth quintile.</title>',
           '<rect width="940" height="414" fill="#f2f7f6"/>',
           '<g font-family="Arial, sans-serif" font-size="18" fill="#102e3e">',
           '<text x="32" y="45" font-size="25" font-weight="bold">Foundational skills by household wealth</text>',
           '<text x="32" y="78">Nepal  ·  2024–25  ·  Children aged 7–14  ·  Share demonstrating each skill</text>']
    for x, skill, color in [(180, 'Numeracy', '#007566'), (560, 'Reading', '#b84e1f')]:
        series = data[skill]['All']['levels']
        out.append(f'<text x="{x}" y="126" fill="{color}" font-weight="bold">{skill}</text>')
        for i, group in enumerate(('Poorest', 'Second', 'Middle', 'Fourth', 'Richest')):
            y = 166+42*i
            v = series[group][1]
            if x == 180:
                out.append(f'<text x="32" y="{y}">{group}</text>')
            out.extend([f'<rect x="{x}" y="{y-15}" width="260" height="15" fill="#dae5e5"/>',
                        f'<rect x="{x}" y="{y-15}" width="{2.6*v:.2f}" height="15" fill="{color}"/>',
                        f'<text x="{x+272}" y="{y}" fill="{color}" font-weight="bold">{v:.1f}%</text>'])
    out.extend(['<text x="32" y="385" font-size="16">Source: Nepal MICS 2024–25, tables LN.4.1 and LN.4.2. Each track represents 100%.</text>',
                '</g></svg>'])
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    (DOCS/'wealth.svg').write_text(chart(), encoding='utf8', newline='\n')
