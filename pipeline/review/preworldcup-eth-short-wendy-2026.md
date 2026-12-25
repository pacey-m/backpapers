# Pre-World-Cup Ethereum Short (`preworldcup-eth-short-wendy-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Examining the return dynamics of Bitcoin and Ethereum around major international football tournaments (Wendy Wendy, Hansen Tandra, Mochammad Ridwan Ristyawan, 2026). https://doi.org/10.21511/imfi.23(4).2026.16
- Found by: openalex (`doi:10.21511/imfi.23(4).2026.16#pre-world-cup-ethereum-short`); text used: abstract only (open-access PDF: GET https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/25563/IMFI_2026_04_Wendy.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- One of several strategies in this paper: Pre-World-Cup Ethereum short: Short ETH-USD during the 30 calendar days before each World Cup start (2018, 2022, 2026) and hold cash otherwise, daily rebalance, based on the paper's negative pre-tournament Ethereum coefficient.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports a negative pre-tournament Ethereum return coefficient around the FIFA World Cup. That gives a simple calendar short on ETH-USD, which is testable with free daily crypto prices and is distinct from the main entry, which trades Bitcoin during the tournament.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the three windows as inclusive date ranges. Return -1.0 for ETH-USD inside a window and 0.0 outside. Compare using the UTC calendar date of the decision. No lookback is needed; the window dates are fixed, so they do not depend on price history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review preworldcup-eth-short-wendy-2026 --match yes` (or `--match no --note "..."`)
