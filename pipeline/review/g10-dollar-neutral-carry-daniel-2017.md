# Dollar-Neutral G10 Carry (Top Three minus Bottom Three) (`g10-dollar-neutral-carry-daniel-2017`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051#dollar-neutral-g10-carry`); text used: abstract only (no open full text)
- One of several strategies in this paper: Dollar-neutral G10 carry: At each month-end, sort the G10 currencies by interest rate, go long the top three and short the bottom three versus USD in equal weights (dollar-neutral), using the G10 USD pairs.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A dollar-neutral G10 carry sort needs only daily currency prices and interest rates, which the forex engine provides. It is a cross-sectional spread with no net dollar position, so it differs from a dollar-carry main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The sign of the rate difference must be flipped for the USD_XXX pairs before ranking, and the weight sign flipped again when setting positions. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example use (1/3)*(1 - 1e-12)). Return zero weights for unselected pairs. The first decision is the first month-end with rates available; no price lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-dollar-neutral-carry-daniel-2017 --match yes` (or `--match no --note "..."`)
