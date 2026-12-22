# VIX-Conditioned Investing-vs-Funding Currency Spread (`vix-fear-carry-spread-smales-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: FX Market Returns and Their Relationship to Investor Fear (Lee A. Smales, Jardee N. Kininmonth, 2016). https://doi.org/10.1111/irfi.12083
- Found by: openalex (`doi:10.1111/irfi.12083`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a directional link between VIX changes and returns of high-yield (investing) versus low-yield (funding) currencies. It can be turned into a VIX-conditioned carry-spread rule using currency ETFs and ^VIX as a signal. This is a loose proxy, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the adjusted close of ^VIX as signal only (weight 0). Compare the VIX close with the mean of the last 10 closes including today. Weights sum to zero net, gross 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-fear-carry-spread-smales-2016 --match yes` (or `--match no --note "..."`)
