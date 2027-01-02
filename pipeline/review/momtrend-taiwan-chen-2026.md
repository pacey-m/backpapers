# Taiwan Large-Cap Momentum with a 200-Day Basket Trend Filter (`momtrend-taiwan-chen-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Staying Invested vs. Cash-Exit Timing: Pre-Registered Out-of-Sample Evidence on Systematic Equity Rules in Taiwan (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25836203
- Found by: openalex (`doi:10.5281/zenodo.25836203`); text used: full text (https://zenodo.org/records/25836204/files/P4_Preprint_Manuscript_SEF_Submitted.pdf), read in memory, references and proofs removed (4,681 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests long-only rules on 15 Taiwan Stock Exchange large-cap stocks, with idle money in Taiwanese bank deposits. The engine has no Taiwan stock market, and US stocks or a US-listed Taiwan fund would not be the same strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.689, annual return: None, annual vol: None
- Where: Table 2, Full SR column, primary rule E_MomTrend_12-1m_K3_SMA200_M, 2008-2026, net of baseline costs. The same table gives an out-of-sample (2018-2026) Sharpe of 0.732.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momtrend-taiwan-chen-2026 --match yes` (or `--match no --note "..."`)
