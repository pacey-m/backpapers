# A–H Pairs Trading Proxy (ASHR vs FXI) (`ah-pairs-proxy-ashr-fxi-du-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Stock connect and the decline of cross-market arbitrage: evidence from A–H pairs trading (科南 杜, Zach Zhizhong Zhou, Sihan Kang, Jun Li, 2026). https://doi.org/10.1080/13504851.2026.2770799
- Found by: openalex (`doi:10.1080/13504851.2026.2770799`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes A–H pairs trading, a threshold-based convergence strategy on dual-listed stocks. A US-listed ETF pair (ASHR for A-shares against FXI for H-shares and red chips) can proxy it with daily closes, so I implemented it from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
State machine using position entry date. z uses the last 60 closes inclusive. Remain flat until at least 60 sessions of history exist. Weights: ASHR and FXI opposite signs, 0.5 each. The 20-session limit counts sessions since entry.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ah-pairs-proxy-ashr-fxi-du-2026 --match yes` (or `--match no --note "..."`)
