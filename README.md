# Who is learning? Education equity in Nepal

[Explore the data](https://xiaotong-gabeng.github.io/child-learning-inequality/) · [One-page policy brief](docs/brief.pdf) · [96 estimates](docs/estimates.csv) · [20 comparisons](docs/gaps.csv)

**Would a programme focused only on the poorest households reach the children with the lowest foundational skills?** Nepal’s 2024–25 Multiple Indicator Cluster Survey (MICS) suggests a reason to look more broadly. Among children aged 7–14, 20.6% in the poorest wealth quintile and 20.4% in the second quintile demonstrated foundational numeracy. The richest quintile reached 56.8%. The data cannot distinguish a 0.2-point difference from sampling noise in this analysis.

![Numeracy from poorest to richest was 20.6%, 20.4%, 27.3%, 35.5% and 56.8%. Reading was 34.1%, 28.6%, 34.7%, 37.5% and 55.4%.](docs/wealth.svg)

## What the choice of measure changes

The share demonstrating foundational reading was 39.2% in 2019 and 37.1% in 2024–25. For numeracy the corresponding estimates were 36.8% and 30.6%. These national estimates conceal different patterns by wealth, residence and sex.

| Gap in percentage points | Reading 2019 | Reading 2024–25 | Numeracy 2019 | Numeracy 2024–25 |
|---|---:|---:|---:|---:|
| Richest minus poorest | 22.9 | 21.3 | 36.7 | 36.2 |
| Highest minus lowest across all five quintiles | 22.9 | 26.8 | 36.7 | 36.4 |
| Urban minus rural | 5.4 | 1.8 | 12.5 | 6.3 |
| Girls minus boys, nationally | +2.2 | +4.6 | −2.1 | −3.0 |

**Wealth.** The reading gap between the wealthiest and poorest groups shrank by 1.6 points. Yet the full range grew by 3.9 points. The second quintile went from 37.7% to 28.6%, below the poorest quintile’s 34.1% in the second survey. A comparison of the two endpoints alone misses this shift. Selecting extremes can magnify sampling variation, so the range is a descriptive sensitivity check.

**Residence.** The urban–rural numeracy gap narrowed by 6.2 points. The urban estimate fell by 8.5 points (41.3% to 32.8%) and the rural estimate by 2.3 (28.8% to 26.5%). A smaller gap can coexist with lower attainment in both groups.

**Sex.** In 2024–25, girls had a higher reading estimate (39.4% vs 34.8%) and a lower numeracy estimate (29.1% vs 32.1%) than boys nationally. The explorer lets you check both outcomes separately within each wealth and residence group.

**Implication for a pilot.** Compare a simple needs-based assessment with a wealth-only eligibility rule. Include children outside school. Track which children each rule would miss, then report participation and learning by quintile and residence. This would require new or authorised individual-level data. The aggregate tables cannot identify individual children or estimate programme effects.

## Evidence and reproducibility

The source reports are public household surveys conducted by Nepal’s statistical agencies with UNICEF. Page numbers below count PDF pages from 1, including covers.

| Report | Reading LN.4.1 | Numeracy LN.4.2 |
|---|---|---|
| [CBS and UNICEF, Nepal MICS 2019](https://www.unicef.org/nepal/reports/multiple-indicator-cluster-survey-final-report-2019) | 376, 379 | 380, 383 |
| [NSO and UNICEF, Nepal MICS 2024–25](https://www.unicef.org/nepal/reports/multiple-indicator-cluster-survey-2024-25) | 245, 248–249 | 250, 253 |

- The unit is a published percentage for ages 7–14, across all grades and school attendance statuses. The grade 2/3 rows used for SDG 4.1.1 have a different population. Reading combines oral reading and comprehension. Numeracy requires number reading, number discrimination, addition and pattern completion.
- Each survey contributes two outcomes × eight groups × three sex categories. Groups overlap. Use the published **All** column directly. The reported counts are carried through for source checks only. Rounding can prevent subtotals from adding exactly.
- We subtract published percentages at one-decimal precision. A gap is the first named group minus the second. Change is 2024–25 minus 2019. Each array in [analysis.json](docs/analysis.json) contains the earlier value, later value and change. Levels use percent, differences use percentage points.
- Wealth is a relative asset ranking within each wave. These are repeated cross-sections. Age mix, language and group composition may differ. The 2024–25 reading assessment was in Nepali (PDF p. 244). The analysis does not adjust for these differences or compute design-based uncertainty. It supports descriptive comparisons only.
- **2019 comparability warning.** PDF p. 375 describes shifted responses in pattern recognition and exclusions. Its narrative gives 49.6% for number reading, while the national row of LN.4.2 gives 61.6% for that component. We retain the published composite of 36.8% without attempting a correction. Prioritise within-wave comparisons until the discrepancy can be resolved.

### Run locally

Python 3.10+ is sufficient to reproduce the calculations and SVG from the included CSV. Run from the repository root.

```sh
python analyze.py
python chart.py
python -m unittest -v
python -m http.server 8000 --directory docs --bind 127.0.0.1
```

Open [the local explorer](http://127.0.0.1:8000/). The page loads the generated JSON over HTTP and uses no external scripts.

To verify the CSV from scratch, install Poppler’s `pdftotext` on PATH and run `python extract.py --check`. The script downloads both reports to a temporary directory, verifies their SHA-256 fingerprints and compares 96 cells and their metadata. For an offline check, pass `--pdf-dir PATH` with `2019.pdf` and `new.pdf` inside. Omit `--check` to regenerate the snapshot. Direct report URLs, page selections and column positions are in [extract.py](extract.py).

To rebuild the PDF, run `python -m pip install -r requirements.txt` followed by `python brief.py`. The narrative in the brief, site and report is specific to these two survey editions. Review it manually if the input changes.

Independent student portfolio analysis using public aggregate tables. No affiliation with or endorsement by UNICEF or Nepal’s statistical agencies.
