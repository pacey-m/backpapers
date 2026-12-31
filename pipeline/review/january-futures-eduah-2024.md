# January Effect in Bond, Commodity and Currency Futures (`january-futures-eduah-2024`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Comparative analysis of stochastic seasonality, January effect and market efficiency between emerging and industrialized markets (Nancy Eduah, Godwin Debrah, Emmanuel Kojo Aidoo, Felix O. Mettle, 2024). https://doi.org/10.1016/j.heliyon.2024.e28301
- Found by: openalex (`doi:10.1016/j.heliyon.2024.e28301#january-effect-in-non-equity-futures`); text used: full text (https://www.ncbi.nlm.nih.gov/pmc/articles/11004529), read in memory, references and proofs removed (9,757 characters)
- One of several strategies in this paper: January effect in non-equity futures: Apply the same long-in-January, flat-otherwise calendar rule in equal weights to Treasury, energy, metal, grain, livestock and currency futures (ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F), traded at month boundaries. The paper tests only stock markets, so this is an extension to other asset classes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's January-effect test compares January returns with those of the other months, a calendar rule that needs only prices. Applying it unchanged to non-equity futures is a direct extension, although the paper itself studies only stock markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole rule: the futures markets traded
- Rule 2: found in the paper (Section 1, Introduction); our own choice: Applying it to non-equity futures
- Rule 3: found in the paper (Section 4.3, Test for January effect); our own choice: Long position as the trading translation, equal weights of 1/15, no volatility scaling
- Rule 4: found in the paper (Section 4.3, Test for January effect); our own choice: Being flat outside January and filling at the next session's close

## Notes from extraction to coding
Monthly rebalance. If the decision date's month is December, return +1/15 for each of the 15 futures; otherwise return 0 for all. No lookback or warm-up is needed. If a market has no valid price on the decision date, give it weight 0 and do not redistribute its share to the others. Returning zero in February through November is harmless because the portfolio is already flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-futures-eduah-2024 --match yes` (or `--match no --note "..."`)
