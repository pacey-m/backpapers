# Month-End Flow Days in Turkish Equities (`flow-days-bist-kayacetin-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Infrequent Rebalancing and Risk Deferral Effects in Borsa Istanbul Stock Returns (Nuri Volkan Kayacetin, 2026). https://doi.org/10.2139/ssrn.7683303
- Found by: ssrn (`doi:10.2139/ssrn.7683303`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a calendar rule: hold Turkish equities during an eight-day window around each month-end and stay in cash otherwise. It needs only daily prices, so it can be tested with the US-listed iShares MSCI Turkey ETF (TUR) as a proxy for BIST100.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Session positions near month-end need knowledge of future sessions. Estimate them by counting weekdays from t+1 to the last calendar day of t's month with np.busday_count, optionally removing known US holidays such as Memorial Day, July 4, Labor Day, Thanksgiving and Christmas if easily computed. Session t is position -k when k-1 weekdays remain after it (for example, t is the last session when 0 remain). Sessions +1 and +2 are the first and second sessions of the month, found by checking whether one or two of the sessions in the price history (including t) fall in the current month. Hold TUR at weight 1.0 if t is at position -6 to -1 or +1 to +2; otherwise hold 0. On the first decision, apply the same rule.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review flow-days-bist-kayacetin-2026 --match yes` (or `--match no --note "..."`)
