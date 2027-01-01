"""Build the one-page brief from the validated estimates."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from analyze import DOCS, load

ink, green, rust, pale, muted = '#102E3E', '#007566', '#B84E1F', '#E9F4F1', '#455E69'
w, h = A4
pdf = canvas.Canvas(str(DOCS/'brief.pdf'), pagesize=A4, invariant=1)
pdf.setTitle('Nepal | Looking beyond the richest and poorest')
pdf.setAuthor('xiaotong-gabeng')
regular, bold, title = 'Helvetica', 'Helvetica-Bold', 'Times-Bold'


def label(x, y, message, size=11, font=regular, color=ink, right=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont(font, size)
    width = pdf.stringWidth(message, font, size)
    if (x-width if right else x) < 0 or (x if right else x+width) > w:
        raise ValueError(message)
    (pdf.drawRightString if right else pdf.drawString)(x, h-y, message)


def box(x, y, width, height, color):
    pdf.setFillColor(HexColor(color))
    pdf.rect(x, h-y-height, width, height, fill=1, stroke=0)


def para(y, message, size=11, leading=15, color=ink):
    for line in simpleSplit(message, regular, size, w-84):
        label(42, y, line, size, regular, color)
        y += leading
    return y


def link(x, y, message, url):
    label(x, y, message, 9, bold, green)
    width = pdf.stringWidth(message, bold, 9)
    box(x, y+2, width, .5, green)
    pdf.linkURL(url, (x, h-y-3, x+width, h-y+10), relative=0)


def build():
    data = load()
    n, r = [data[s]['All'] for s in ('Numeracy', 'Reading')]
    box(0, 0, w, 161, ink)
    box(0, 0, w, 6, '#80E3C7')
    label(42, 37, 'NEPAL     /     EDUCATION EQUITY                                      POLICY BRIEF     /     AGES 7-14', 10, bold, '#9CF3D6')
    label(42, 79, 'Looking beyond the richest and poorest', 28, title, '#FFFFFF')
    para(108, 'In 2024-25, about one child in five in each of the two lowest wealth groups demonstrated foundational numeracy. A programme targeting only the poorest quintile could miss many children with similar learning needs.', 11.5, 16, '#FFFFFF')
    label(42, 195, 'Foundational skills by household wealth', 20, title)
    label(42, 214, 'Share of children aged 7-14 demonstrating each skill in Nepal, 2024-25. Both panels use a 0-100% scale.', 10, regular, muted)
    label(42, 242, 'QUINTILE', 9, bold, muted)
    for x, skill, series, color in [(147, 'NUMERACY', n, green), (360, 'READING', r, rust)]:
        label(x, 242, skill, 9, bold, color)
        for i, group in enumerate(('Poorest', 'Second', 'Middle', 'Fourth', 'Richest')):
            y = 265+i*25
            value = series['levels'][group][1]
            if x == 147:
                label(42, y, group, 11, bold if i in (0, 1) else regular)
            box(x, y-9, 139, 9, '#E2EBEC')
            box(x, y-9, 1.39*value, 9, color)
            label(x+185, y, f'{value:.1f}%', 11, bold, color, True)
    box(42, 382, w-84, 43, pale)
    label(54, 400, 'Richest minus poorest, 2024-25', 10, bold)
    for x, series, color in [(332, n, green), (545, r, rust)]:
        label(x, 400, '%.1f pp' % series['gaps']['Richest minus poorest'][1], 12, bold, color, True)
    label(54, 416, 'pp = percentage points. Quintiles reflect relative household wealth in each survey.', 9, regular, muted)
    label(42, 460, 'Two ways a smaller gap can mislead', 20, title)
    y = para(483, 'Reading. The richest-poorest gap narrowed from 22.9 points in 2019 to 21.3 in 2024-25. But the second quintile had the lowest reading estimate in 2024-25 (28.6%). Across all five groups the highest-to-lowest gap widened from 22.9 to 26.8 points.')
    y = para(y+8, 'Numeracy. The urban-rural gap fell from 12.5 to 6.3 points. The urban estimate fell from 41.3% to 32.8% and the rural estimate from 28.8% to 26.5%. Both groups had lower estimates in the later survey.')
    label(42, y+21, 'What education teams could test', 20, title)
    y = para(y+43, 'Pilot a brief skills check in both rural and urban settings, including children outside school. Offer practice by assessed need. Track gains and participation across all five wealth groups before expanding the pilot.')
    box(42, y+5, w-84, 1, '#CDDCDD')
    y = para(y+24, 'Evidence limits. These are two separate surveys. Differences are descriptive and have not been tested for statistical significance. The 2019 report flags a recording issue in the pattern task and its methods note differs from table LN.4.2 on component totals. We use the table. The 2024-25 reading assessment was in Nepali.', 9.5, 12, muted)
    if y > 760:
        raise ValueError('Content overlaps sources')
    label(42, 773, 'Sources: Nepal Multiple Indicator Cluster Surveys, tables LN.4.1 and LN.4.2. Links below.', 9, regular, muted)
    root = 'https://www.unicef.org/nepal/reports/multiple-indicator-cluster-survey-'
    link(42, 792, 'CBS & UNICEF 2019', root+'final-report-2019')
    link(170, 792, 'NSO & UNICEF 2024-25', root+'2024-25')
    link(443, 792, 'Data and methods', 'https://github.com/xiaotong-gabeng/child-learning-inequality')
    label(42, 817, 'Independent student analysis. No affiliation with or endorsement by UNICEF.', 9, regular, muted)
    pdf.showPage()
    pdf.save()


if __name__ == '__main__':
    build()
