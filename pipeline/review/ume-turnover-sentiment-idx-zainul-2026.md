# Turnover-Based Sentiment Premium (UME) in Indonesian Stocks (`ume-turnover-sentiment-idx-zainul-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Fama Five-Factor dan Sentiment Premium: Bukti Empiris pada Pasar Saham Indonesia (Zaida Rizqi Zainul, Khaira Amalia Fachruddin, A Sakir, Khairun Amalan, 2026). https://doi.org/10.47747/snfmi.v4i1.3840
- Found by: openalex (`doi:10.47747/snfmi.v4i1.3840`); text used: open-access PDF (https://journal.jis-institute.org/index.php/snfmi/article/download/3840/2605), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's only tradable construct is the long-short sentiment factor UME, which sorts stocks by adjusted share turnover. That signal needs trading volume and shares outstanding, which the engine does not provide, and the market is Indonesian stocks. The paper's other factors (value, profitability, investment) need accounting data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.0217, annual vol: 0.0751
- Where: Table 1 (descriptive statistics), UME column: mean 0.0217 and standard deviation 0.0751 of the sentiment premium over 2013-2023, apparently annual observations. No Sharpe ratio is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ume-turnover-sentiment-idx-zainul-2026 --match yes` (or `--match no --note "..."`)
