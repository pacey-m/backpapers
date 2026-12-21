# Momentum Gated by a Firm-Specific Inattention Proxy (`attention-gated-momentum-jacobs-2016`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Losing sight of the trees for the forest? Attention allocation and anomalies (Heiko Jacobs, Martin Weber, 2016). https://doi.org/10.1080/14697688.2016.1169311
- Found by: openalex (`doi:10.1080/14697688.2016.1169311`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's attention proxy needs news or announcement data, but its implication (momentum works less when investors are inattentive to firm-specific information) can be tested with a price-only proxy on point-in-time S&P 500 members. This is a low-confidence approximation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only use members with complete data over the needed window; skip the month (hold cash) if fewer than 100 qualify. R-squared of a univariate regression equals the squared correlation. The first decision needs about 252+60 sessions of history; return no positions before that.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review attention-gated-momentum-jacobs-2016 --match yes` (or `--match no --note "..."`)
