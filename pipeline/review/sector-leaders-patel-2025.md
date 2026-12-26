# Sector Leaders Proxy: Cap-Weighted minus Equal-Weighted Sectors (`sector-leaders-patel-2025`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Leader vs. Likely Leader Portfolios: Tactical Sector Allocation (Samveg Patel, 2025). https://doi.org/10.3905/jwm.2025.1.287
- Found by: openalex (`doi:10.3905/jwm.2025.1.287`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's firm-level picks need market capitalisation and sector labels, which the engine lacks, but its idea that each sector's largest firms beat the broad sector can be tested loosely with cap-weighted against equal-weighted sector ETFs. It is implemented from the abstract only, as a low-confidence proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Gross exposure is exactly the limit of 2; guard against floating-point excess (for example, multiply all weights by 0.9999). The Invesco RSP* sector tickers were renamed in 2023 and Yahoo carries their earlier history under the new symbols. Return the full target weights on every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sector-leaders-patel-2025 --match yes` (or `--match no --note "..."`)
