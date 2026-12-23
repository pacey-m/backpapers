# January Out-of-Favour Losers Hedged with SPY (`january-outofavour-ls-beyer-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Can you capitalize on the turn-of-the-year effect? (Scott B. Beyer, Luis García‐Feijóo, Gerry Jensen, 2013). https://doi.org/10.1080/09603107.2013.831168
- Found by: openalex (`doi:10.1080/09603107.2013.831168`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a January strategy built on small, out-of-favour stocks. It can be approximated with S&P 500 members using prior-year losers, hedged with SPY, and traded only in January.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return a weights dict only on December and January month-ends, and zero weights otherwise (the SPY hedge is the only non-SP500 name). Stocks need at least 253 sessions of history. Use floor(10% * N) stocks with a minimum of 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-outofavour-ls-beyer-2013 --match yes` (or `--match no --note "..."`)
