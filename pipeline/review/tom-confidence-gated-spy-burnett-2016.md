# Confidence-Gated Turn-of-the-Month in SPY (`tom-confidence-gated-spy-burnett-2016`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Liquidity and investor confidence in the turn-of-the-month regularity (John E. Burnett, 2016). https://doi.org/10.1080/13504851.2016.1184218
- Found by: openalex (`doi:10.1080/13504851.2016.1184218`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes a turn-of-the-month effect that appears only when investor confidence is high, which can be tested with SPY plus a VIX-based confidence proxy. Details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are targets on the decision date and fill at the next close. Needs at least 250 sessions of VIX history before the first decision. Identify the month's first 3 sessions by counting dates in the available history within the current calendar month. Return SPY weight 0 and VIX weight 0 outside the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-confidence-gated-spy-burnett-2016 --match yes` (or `--match no --note "..."`)
