# Small-Minus-Large ETF Spread (IWM vs SPY), Size Factor Proxy (`small-minus-large-etf-spread-karki-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Explaining Stock Returns in Nepal: Application of Single and Multi-factor models (Dipesh Karki, Binam Ghimire, 2016). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html
- Found by: openalex (`title:explaining stock returns in nepal application of single and multi factor models#small-minus-large-etf-spread`); text used: abstract only (open-access PDF: HTTP 403 for https://rgu-repository.worktribe.com/file/2439900/1/KARKI%202016%20Explaining%20stock%20returns)
- One of several strategies in this paper: Small minus large ETF spread: Long IWM and short SPY in equal weights of +0.5/-0.5, rebalanced monthly, as a proxy for the paper's size (SMB) factor.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's size (SMB) factor can be proxied by a constant long IWM / short SPY spread rebalanced monthly. It is a different instrument pair from the value-minus-growth entry. The library already has smb-etf-proxy-ding-2026, which may be a near-duplicate of this spread.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant weights: IWM +0.5, SPY -0.5 at every month-end. No warm-up is needed beyond having prices for both.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review small-minus-large-etf-spread-karki-2016 --match yes` (or `--match no --note "..."`)
