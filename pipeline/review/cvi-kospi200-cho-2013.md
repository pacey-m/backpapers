# Correlated Volume Index Timing of KOSPI200 Futures (`cvi-kospi200-cho-2013`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Using correlated volume index to support investment strategies in Kospi200 future market (Seong-Hyun Cho, Kyong Joo Oh, 2013). https://doi.org/10.7465/jkdi.2013.24.2.235
- Found by: openalex (`doi:10.7465/jkdi.2013.24.2.235`); text used: full text (https://koreascience.or.kr/article/JAKO201311637858166.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests its own volume-based timing rule, but both the signal and the trades rest on KOSPI200 futures prices and volume, mostly on intraday bars. We have no Korean futures data and no instrument on the same index, and a US-listed Korea fund's volume would be a different signal on a different market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0263, annual vol: None
- Where: Section 4.3, p. 242: average yearly return over all bar lengths, window sizes, both strategies and all training/test splits (2006-2012 data, net of slippage and tax). Table 4.1 gives return per unit of deviation by setting, which is not stated to be an annualised Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cvi-kospi200-cho-2013 --match yes` (or `--match no --note "..."`)
