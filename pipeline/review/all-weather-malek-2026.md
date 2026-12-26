# Permanent All-weather Sleeve: Medium- and Short-term Futures Trend (`all-weather-malek-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Hold, Don't Time: The Case for Permanent All-weather Allocations in Multi-strategy Funds (Marc Malek, 2026). https://doi.org/10.2139/ssrn.7825159
- Found by: ssrn (`doi:10.2139/ssrn.7825159`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's idea, permanently holding strategies that earn in both risk-appetite regimes, can be tested with a proxy. The two illustrative strategies are not named, so we assume two futures trend sleeves that are held all the time. This is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns per market and compound them into an index; do not use price levels. Handle missing values per market by using only its valid observations. Run the sleeve B state machine from the start of the available window on every call, so that the function is deterministic and stateless. Check the 20-session entry conditions before the 10-session exits. A long position can flip directly to short, and the reverse. The first decision needs no special handling. Return the full target weights on every daily call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review all-weather-malek-2026 --match yes` (or `--match no --note "..."`)
