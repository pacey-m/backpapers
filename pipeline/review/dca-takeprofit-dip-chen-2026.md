# Take Profits After Rallies, Buy Back on Dips (Taiwan Equity ETFs) (`dca-takeprofit-dip-chen-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Does Selling After Rallies and Buying Back on Dips Beat Dollar-Cost Averaging? Evidence from TWSE Equity ETFs, 2007-2026 (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25833743
- Found by: openalex (`doi:10.5281/zenodo.25833743`); text used: full text (https://zenodo.org/records/25833744/files/P3_Preprint_Manuscript_JEFAS_Submitted.pdf), read in memory, references and proofs removed (3,850 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests take-profit and buy-the-dip rules, but only on six Taiwan-listed ETFs, and the engine has no Taiwan market data. US-listed funds such as EWT follow a different index, trade in other hours and add currency exposure, so they would not be a copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.54, annual return: 0.1014, annual vol: None
- Where: Table IV: lump-sum NT$1,000,000 in 0050, 2007-2026, trailing-peak timing rule +30% take-profit / sell 100% / -10% dip (CAGR 10.14%, Sharpe 0.65 for buy-and-hold by comparison). The monthly-contribution version has no reported Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dca-takeprofit-dip-chen-2026 --match yes` (or `--match no --note "..."`)
