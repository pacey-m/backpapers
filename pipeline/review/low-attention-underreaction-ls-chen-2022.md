# Underreaction Composite Long-Short Among Low-Attention S&P 500 Stocks (`low-attention-underreaction-ls-chen-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Attention and Underreaction-Related Anomalies (Xin Chen, Wei He, Libin Tao, Jianfeng Yu, 2022). https://doi.org/10.1287/mnsc.2022.4332
- Found by: openalex (`doi:10.1287/mnsc.2022.4332`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Media coverage is not available as data, but the paper's core finding is that underreaction anomalies (momentum, 52-week-high) are stronger in low-attention stocks. I test that with a price-only attention proxy on S&P 500 members, and I flag it as a loose proxy with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use about 252 sessions of history and require a full price window; drop stocks with NaNs. The market series is the equal-weighted mean of the same members' daily returns. If fewer than 50 eligible stocks, hold no positions. Weights are 0.5/n_long and -0.5/n_short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review low-attention-underreaction-ls-chen-2022 --match yes` (or `--match no --note "..."`)
