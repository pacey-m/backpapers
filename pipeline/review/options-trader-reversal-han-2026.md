# Following Customer Options Traders in Short-Term Reversals (`options-trader-reversal-han-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Options traders, short-term reversals, and return predictability (Yufeng Han, Dayong Huang, Xiao Xiao, 2026). https://doi.org/10.1016/j.jbankfin.2026.107870
- Found by: openalex (`doi:10.1016/j.jbankfin.2026.107870`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy follows customer options traders' positions among stocks with large recent moves, so its core signal needs customer options order-flow data (for example open/close buy and sell volume by trader type), which no free daily price series provides. A plain short-term reversal on prices alone would drop the paper's contribution, which is the options-flow filter.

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
      `python -m pipeline review options-trader-reversal-han-2026 --match yes` (or `--match no --note "..."`)
