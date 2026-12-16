# Corporate Bond ETF Kurtosis Premium (High minus Low) (`bond-kurtosis-premium-duarte-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Kurtosis Premium and the Cross-Section of Corporate Bond Returns (Diogo Duarte, Mustafa Onur Caglayan, Victor Duarte, Estella Acheampong, 2026). https://doi.org/10.2139/ssrn.7786961
- Found by: ssrn (`doi:10.2139/ssrn.7786961`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's signal (realized kurtosis of daily returns, high minus low) can be approximated with daily prices of corporate bond ETFs. Individual bond data is unavailable, so this is a loose proxy, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily pct_change over the last 63 sessions up to the decision date. Kurtosis is pandas .kurt() (excess). Break ties by ticker order. Weights are zero for any ETF not selected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bond-kurtosis-premium-duarte-2026 --match yes` (or `--match no --note "..."`)
