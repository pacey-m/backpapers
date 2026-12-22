# Global Financial Cycle Factor Beta Long-Short (`global-factor-beta-ls-miranda-agrippino-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: World Asset Markets and the Global Financial Cycle (Silvia Miranda‐Agrippino, Hélène Rey, 2015). https://EconPapers.repec.org/RePEc:nbr:nberwo:21722
- Found by: openalex (`title:world asset markets and the global financial cycle`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and it gives no trading rule. The tradable idea we derived is to extract the global risky-asset factor from daily returns and run a monthly long-short on each asset's beta to it. This is a loose proxy of the paper's idea.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy eigh on the correlation matrix. Fix the eigenvector sign so the sum of loadings is positive. Skip the rebalance if fewer than 250 sessions are available. Drop ETFs with missing data in the window. Betas should be positive for nearly all of them; apply max(beta, 0.1) before inverting.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review global-factor-beta-ls-miranda-agrippino-2015 --match yes` (or `--match no --note "..."`)
