# Value Minus Growth ETF Spread (HML Proxy) (`value-minus-growth-etf-spread-karki-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Explaining Stock Returns in Nepal: Application of Single and Multi-factor models (Dipesh Karki, Binam Ghimire, 2016). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html
- Found by: openalex (`title:explaining stock returns in nepal application of single and multi factor models#value-minus-growth-etf-spread`); text used: abstract only (open-access PDF: HTTP 403 for https://rgu-repository.worktribe.com/file/2439900/1/KARKI%202016%20Explaining%20stock%20returns)
- One of several strategies in this paper: Value minus growth ETF spread: Long IWD and short IWF in equal weights of +0.5/-0.5, rebalanced monthly, as a proxy for the paper's value (HML) factor.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's value (HML) factor can be proxied by a long value / short growth ETF spread (IWD minus IWF), which is testable with free daily prices. Details are filled with standard choices and documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Always hold +0.5 IWD / -0.5 IWF; on each month-end return these target weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-minus-growth-etf-spread-karki-2016 --match yes` (or `--match no --note "..."`)
