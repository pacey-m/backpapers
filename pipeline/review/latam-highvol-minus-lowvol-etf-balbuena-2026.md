# Latin America High-Minus-Low Volatility Country ETF Spread (`latam-highvol-minus-lowvol-etf-balbuena-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Does the betting against beta strategy work in Latin American equity markets? Evidence from Brazil, Chile, Mexico, and Peru (Paula Ferreira Balbuena, Raphael Moses Roquete, 2026). https://doi.org/10.1590/1808-057x20262676
- Found by: openalex (`doi:10.1590/1808-057x20262676#betting-against-volatility-high-minus-low-on-latin-american-`); text used: abstract only (no open full text)
- One of several strategies in this paper: Betting against volatility, high-minus-low, on Latin American ETFs: Contrarian version based on the paper's BAV finding: each month, go long the 2 highest-volatility ETFs among EWZ, ECH, EWW, EPU and ARGT and short the 2 lowest, ranked on 252-session realised volatility, with equal gross weights on the two legs.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's BAV finding (high-volatility stocks beat low-volatility ones in Latin America) can be tested as a monthly long-short spread across Latin American country ETFs using only daily closes. This is the contrarian high-minus-low volatility version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns from adjusted closes. The weights sum to zero and gross is 1.0. If fewer than 5 ETFs have enough history, return no change or all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review latam-highvol-minus-lowvol-etf-balbuena-2026 --match yes` (or `--match no --note "..."`)
