# Carry*: Sorting Currencies on Long-Run Interest Rate Differentials (`carry-star-kaebi-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Following the Stars: Long-Run Rates in the Carry Trade (Mohammed Mehdi Kaebi, Igor Ferreira Batista Martins, 2026). https://doi.org/10.2139/ssrn.7684526
- Found by: ssrn (`doi:10.2139/ssrn.7684526`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The carry* signal is each country's estimated long-run nominal rate, the fair value of its 10-year government bond yield given inflation and growth. It needs foreign 10-year yields and macro data (CPI, GDP growth) that no free daily price series in the engine provides; the engine only has short-rate differentials. A smoothed short-rate differential would just reproduce static carry, which the paper explicitly beats.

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
      `python -m pipeline review carry-star-kaebi-2026 --match yes` (or `--match no --note "..."`)
