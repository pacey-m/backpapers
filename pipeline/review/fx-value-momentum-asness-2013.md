# G10 Currency Value and Momentum Blend (`fx-value-momentum-asness-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#g10-currency-value-momentum-blend`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 currency value-momentum blend: Monthly cross-sectional long-short on G10 currency pairs using a 50/50 blend of 12-month momentum and long-term reversal as the value proxy.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The value and momentum blend on G10 currencies needs only daily exchange rates, which the engine provides. The value signal has to be shortened to fit the history window and cannot be adjusted for inflation.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices by taking the last row of each calendar month in the history; the decision date's own close is month t. With month-end series m, momentum = m[-2]/m[-13] - 1 and value = log(mean(m[-31:-24]) / m[-1]); check that the slice holds exactly seven values (t-30 to t-24). Invert the USD_XXX pairs before computing either signal. Rank with pandas rank(method='average') over all ten currencies, including USD with signal 0. The interest-rate differences are not used in the signals. Gross pair exposure is at most 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-value-momentum-asness-2013 --match yes` (or `--match no --note "..."`)
