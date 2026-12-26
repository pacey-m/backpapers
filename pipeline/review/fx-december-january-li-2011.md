# Currency December Strength and January Reversal (`fx-december-january-li-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Monthly seasonality in currency returns: 1972-2010 (Bin Li, Benjamín Liu, Robert J. Bianchi, Jen‐Je Su, 2011). http://hdl.handle.net/10072/42725
- Found by: openalex (`title:monthly seasonality in currency returns 1972 2010`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a calendar rule on major currencies against the dollar (strong December, reversal in January), which can be tested directly with daily G10 currency pairs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the second weekday after t with calendar arithmetic only (for example pandas t + 2 * pd.offsets.BDay()); do not look at future data. Holidays are ignored. Derive the current state from the positions held (the sign of the EUR_USD weight: positive = long, negative = short, none = flat) and return 'no change' if it equals the target state. On the first call, open the target state if it is not flat. If a pair has no price on the decision date, give it weight 0 and do not redistribute its weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-december-january-li-2011 --match yes` (or `--match no --note "..."`)
