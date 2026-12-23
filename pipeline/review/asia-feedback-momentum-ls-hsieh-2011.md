# Positive-Feedback Momentum Across Emerging Asian Country ETFs (`asia-feedback-momentum-ls-hsieh-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Evidence of herding and positive feedback trading for mutual funds in emerging Asian countries (Meng‐Fen Hsieh, Tzu‐Yi Yang, Yu‐Tai Yang, Jen-Sin Lee, 2011). https://doi.org/10.1080/14697688.2010.506882
- Found by: openalex (`doi:10.1080/14697688.2010.506882`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports that fund flows into Asian markets chase past stock returns and currency appreciation, so the testable idea is momentum (positive feedback) across Asian emerging-market country ETFs, implemented as a long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip any ETF with fewer than 63 sessions of history on the decision date. Weights for the 4 unselected ETFs are 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review asia-feedback-momentum-ls-hsieh-2011 --match yes` (or `--match no --note "..."`)
