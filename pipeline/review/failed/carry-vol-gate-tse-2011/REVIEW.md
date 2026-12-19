# G10 Currency Carry with a High-Volatility Gate (`carry-vol-gate-tse-2011`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: The relationship between currency carry trades and U.S. stocks (Yiuman Tse, Lin Zhao, 2011). https://doi.org/10.1002/fut.20516
- Found by: openalex (`doi:10.1002/fut.20516`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper studies how carry trades and stocks co-move rather than a strategy, but its finding that volatility spills from stocks to carry trades and that markets are more correlated in high-volatility periods yields a testable rule. We implement a G10 carry strategy that is switched off in high-volatility regimes. Only the abstract was available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Sign flip for USD_xxx pairs: the currency's carry is the negative of the pair's base-minus-quote rate difference, and a long position in that currency is a short pair weight. For the gate, compute the basket return series by applying each week's weights to subsequent daily pair returns (use prior-day weights to avoid look-ahead), or a simpler approximation: apply the current weights to historical pair returns. If fewer than 250 sessions of history are available, hold the carry weights without gating.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-vol-gate-tse-2011 --match yes` (or `--match no --note "..."`)
