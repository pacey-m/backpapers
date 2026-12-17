# Visual Peer Return Reversal (price-path similarity proxy) (`visual-peer-reversal-cao-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: When Charts Help and Mislead: Visual Peer Effects in Stock Markets (Jie Cao, Amit Goyal, Ruijing Yang, Xintong Zhan, Qiruo Zhang, 2026). https://doi.org/10.2139/ssrn.7812722
- Found by: ssrn (`doi:10.2139/ssrn.7812722`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The core idea (stocks whose chart-shape peers rose recently tend to underperform) can be approximated from daily prices by matching normalized price paths among S&P 500 members, as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaNs in the 60-session window. Set the diagonal of the correlation matrix to -inf before taking the top 10. Use only closes up to and including the decision date. If fewer than 100 stocks are valid, hold the previous weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review visual-peer-reversal-cao-2026 --match yes` (or `--match no --note "..."`)
