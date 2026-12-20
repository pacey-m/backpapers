# Intraday Lag-Two Sign Reversal on SPY (`lag2-sign-reversal-spy-alonso-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Zero-Day Options on a Strike Grid: Gamma Concentration and Return Variance (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.25248964
- Found by: openalex (`doi:10.5281/zenodo.25248964`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core tradable observation is that the signs of intraday SPX returns at lag two lean toward reversal (agreement slightly below 50%), and that can be tested with SPY intraday bars. The 0DTE gamma-concentration measurements themselves need option data, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Aggregate 1-minute data to 30-minute bars anchored at 09:30. Never compute returns across overnight. Orders fill one minute after the decision per engine rules. On the first decisions of the day (before two same-day bar returns exist), hold flat. The 15:30 decision sets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lag2-sign-reversal-spy-alonso-2026 --match yes` (or `--match no --note "..."`)
