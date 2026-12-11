# Expected Idiosyncratic Volatility as Arbitrage Risk within Mispricing Groups (`expected-ivol-mispricing-detzel-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: Two Idiosyncratic Volatility Puzzles (Andrew L. Detzel, 2026). https://doi.org/10.2139/ssrn.7731819
- Found by: ssrn (`doi:10.2139/ssrn.7731819#expected-ivol-within-mispricing-groups`); text used: abstract only (no open full text)
- One of several strategies in this paper: Expected IVOL within mispricing groups: Sort stocks on the Stambaugh-Yu-Yuan mispricing score, then within the overpriced group short high expected-IVOL stocks and buy low expected-IVOL stocks, and do the reverse among underpriced stocks; monthly rebalance with holdings of up to two years. The mispricing score needs accounting data, so this variant is likely not replicable.
- Model: claude-opus-5-5
- Decision: not_replicable. The signal conditions expected-IVOL sorts on the Stambaugh-Yu-Yuan mispricing score, which combines 11 anomaly ranks that are mostly accounting-based (accruals, asset growth, investment, profitability, net stock issues, O-score and others). Free daily prices cannot supply these, and a price-only proxy would drop the core conditioning variable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review expected-ivol-mispricing-detzel-2026 --match yes` (or `--match no --note "..."`)
