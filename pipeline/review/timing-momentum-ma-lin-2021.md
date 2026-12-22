# Timing Momentum: Moving-Average Filter on the Winners-Minus-Losers Portfolio (`timing-momentum-ma-lin-2021`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A timing momentum strategy (Chaonan Lin, Nien‐Tzu Yang, Robin K. Chou, Kuan‐Cheng Ko, 2021). https://doi.org/10.1111/acfi.12825
- Found by: openalex (`doi:10.1111/acfi.12825`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a moving-average timing filter applied to the price-momentum (winners-minus-losers) portfolio, which can be built from daily prices of S&P 500 members. Details are not given, so I filled them with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end sessions from the provided price window. If fewer than 7 month-end points or too little history are available, stay in cash. Momentum at past month-end s uses prices at s-252 and s-21 sessions, so 6 months back needs about 400 sessions. Require at least 50 stocks with valid scores; decile size is at least 1 stock. Past WML returns use only stocks with valid prices over the holding month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review timing-momentum-ma-lin-2021 --match yes` (or `--match no --note "..."`)
