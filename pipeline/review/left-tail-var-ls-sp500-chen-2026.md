# Left-Tail Risk (VaR/ES) Long-Short on S&P 500 Stocks (`left-tail-var-ls-sp500-chen-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Left-Tail Risk and Individual Stock Expected Cross-Sectional Returns: Evidence from China (Cong Chen, Ziwei Zhu, Hairui Wang, Zhenhua Zhang, 2026). https://doi.org/10.1080/1540496x.2026.2777597
- Found by: openalex (`doi:10.1080/1540496x.2026.2777597`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a cross-sectional anomaly (high VaR/ES stocks earn lower returns) that can be computed from daily prices; it is tested here on S&P 500 members as a long-short spread.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the number of tail observations = max(1, round(0.05*n)). Drop stocks with missing data. Equal weights within each leg; if fewer than 25 stocks have valid scores, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review left-tail-var-ls-sp500-chen-2026 --match yes` (or `--match no --note "..."`)
