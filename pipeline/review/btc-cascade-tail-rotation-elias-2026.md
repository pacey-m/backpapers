# Bitcoin-Gated Rotation Down the Crypto Cascade (`btc-cascade-tail-rotation-elias-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Timing the Window: A gated regime engine for issuance and rotation in crypto-asset markets — architecture, calibration from operator heuristics, and conditional derivations for cascade rotation and treasury-levered equity exposure (Marcos Elias-Eliashberg Elias, Marcos Eduardo Elias Eliashberg Elias, 2026). https://doi.org/10.5281/zenodo.24284380
- Found by: openalex (`doi:10.5281/zenodo.24284380`); text used: full text (https://zenodo.org/records/24284381/files/HSQ-WP-2026-11-001v2_Timing_the_Window%20(1).pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's first derivation (D1) is a testable trading rule on crypto daily prices: move from bitcoin down the cascade only when four conditions hold together. The earlier summary was wrong to hold an altcoin basket through every bitcoin uptrend, because the paper's default is bitcoin and the substitution is the narrow exception.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.4, p. 6); our own choice: The specific tier-2 coins, equal weighting and leaving out tier 3.
- Rule 2: found in the paper (Section 6.5, p. 10); our own choice: Measuring the trend as a positive 90-day bitcoin return.
- Rule 3: found in the paper (Section 7.2, p. 12); our own choice: The 365-day mean as the historical axis.
- Rule 4: found in the paper (Section 4.4, p. 7); our own choice: The 30-day horizon and zero activation threshold.
- Rule 5: found in the paper (Section 7.1, Proposition 1, p. 11); our own choice: Weekly sampling, the 26-week window and lags of 0 to 4 weeks.
- Rule 6: found in the paper (Section 8.1, p. 15); our own choice: Comparing depth with 7 days earlier, the choice of k = D + 1 and full allocation.
- Rule 7: found in the paper (Section 8.1, p. 16); our own choice: Holding bitcoin as the default in expansion.
- Rule 8: our own choice: Holding cash outside expansion and trading only when the target changes.

## Notes from extraction to coding
Crypto calendar: every day is a session. Coin histories start 2017-11-09, so the 365-day ratio axis is first available in November 2018. Return all-zero weights until the axis, the 90-day regime and at least 30 weekly returns (26 plus 4 lags) exist. If a tier-2 coin lacks data for a calculation, average over the available members and split the weight among them. For the lag test, build 30 weekly returns ending today, stepping back 7 rows at a time. For lag L, pair BTC[t-L] with tier[t] for the 26 latest t. Ties in the maximum correlation go to the smallest lag. The depth 7 days earlier is computed with the same formula on data ending 7 rows back. Return 'no change' when the target state (cash, BTC, ETH, tier 2) is the same as the current holding. The state can be inferred from the current positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-cascade-tail-rotation-elias-2026 --match yes` (or `--match no --note "..."`)
