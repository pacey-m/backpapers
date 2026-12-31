# Distress-Screened Smallest Stocks in China's Main Board (`st-screened-smallcap-li-2026`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Beyond Rank IC: Can Simple Risk Filters Outperform Machine Learning in Chinese Small-Cap Investing? (Tingjun Li, 2026). https://doi.org/10.5281/zenodo.25746507
- Found by: openalex (`doi:10.5281/zenodo.25746507`); text used: full text (https://zenodo.org/records/25758775/files/Beyond%20Rank%20IC%20Can%20Simple%20Risk%20Filters%20Outperform%20Machine%20Learning%20in%20Chinese%20Small-Cap%20Investing%20.pdf), read in memory, references and proofs removed (4,857 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy buys the smallest Chinese Main Board A-shares after excluding exchange risk-warning (ST/*ST) stocks. It needs point-in-time market capitalisations, warning flags and a listing universe that includes delisted firms, none of which our data holds.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.82, annual return: 0.2418, annual vol: 0.336
- Where: Table 1, p. 3: screened size rule (ten smallest eligible stocks), September 2020 to August 2026, net of 15 bp per side, zero delisting recovery, zero risk-free rate; return is the compound annual growth rate.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review st-screened-smallcap-li-2026 --match yes` (or `--match no --note "..."`)
