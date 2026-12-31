# Weekly Low-Volatility 20-Stock S&P 500 Sleeve (`lowvol-top20-sp500-helm-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Three Pre-Registered Bets: A One-Shot Out-of-Sample Test of Retail Strategy Candidates (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781529
- Found by: openalex (`doi:10.6084/m9.figshare.34781529#low-volatility-20-stock-us-equity-sleeve`); text used: full text (https://figshare.com/articles/preprint/Three_Pre-Registered_Bets_A_One-Shot_Out-of-Sample_Test_of_Retail_Strategy_Candidates/34781529/1/files/70636365.pdf), read in memory, references and proofs removed (2,893 characters)
- One of several strategies in this paper: Low-volatility 20-stock US equity sleeve: Each month, hold the 20 S&P 500 members with the lowest trailing volatility of daily returns (for example over 252 sessions) in equal weight, long-only. The paper's quality screen needs fundamentals, so this would be a price-only proxy of sleeve C.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Appendix D tests a low-volatility-only version of the 20-stock weekly sleeve, which needs only daily prices of point-in-time S&P 500 members. The sleeve frozen into bet C adds four accounting features we do not have, so this price-only variant is the one built.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.55, annual return: None, annual vol: None
- Where: Appendix D, 'Stock-feature variants': validation Sharpe ratio of the lowvol-only sleeve (20 names, weekly), validation period January 2016 to February 2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix A, sleeve rules, Frequency); our own choice: Execution at the next close instead of the next open (engine constraint).
- Rule 2: found in the paper (Appendix A, sleeve rules, Universe); our own choice: 253 closes to obtain 252 returns; filer mapping not applied.
- Rule 3: found in the paper (Appendix A, sleeve rules, Universe); our own choice: 'Followed by' taken as the next day; only data up to the decision date.
- Rule 4: found in the paper (Appendix C, Features; Appendix D, Stock-feature variants)
- Rule 5: found in the paper (Appendix A, sleeve rules, Score)
- Rule 6: found in the paper (Appendix A, sleeve rules, Hysteresis)
- Rule 7: found in the paper (Appendix A, sleeve rules, Hysteresis); our own choice: 100% of NAV because the sleeve is run stand-alone.
- Rule 8: found in the paper (Appendix B, Execution); our own choice: The approximation of the band by trading only when holdings change.

## Notes from extraction to coding
The universe is the columns supplied for that date's S&P 500 members. Compute returns without forward-filling across long gaps; require 252 valid returns in the last 253 closes. 'Currently held' means the stocks with a non-zero position. A held stock that has left the index or is no longer scored is sold. The hysteresis threshold is strict: rank < 0.2 * n_scored. Return 'no change' only if the new set equals the held set exactly. If fewer than 20 stocks are scored, hold all of them in equal weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lowvol-top20-sp500-helm-2026 --match yes` (or `--match no --note "..."`)
