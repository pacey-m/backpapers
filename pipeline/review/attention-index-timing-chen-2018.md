# Price-Based Investor Attention Index Market Timing (`attention-index-timing-chen-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Investor Attention and Stock Returns (Jian Chen, Guohao Tang, Jiaquan Yao, Guofu Zhou, 2018). https://doi.org/10.1017/s0022109021000090
- Found by: openalex (`doi:10.1017/s0022109021000090`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's index uses Google search volume, news and volume proxies, which are not available, so only the price-based attention proxies can be built. A price-only version of the idea (high attention predicts lower next-month market returns) is testable, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end decisions. The z-score window of 251 daily observations needs about 252+251 sessions of history, so the first decision is made once enough history exists. Treat a zero standard deviation as an index of 0, which means long.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review attention-index-timing-chen-2018 --match yes` (or `--match no --note "..."`)
