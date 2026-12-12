# Post-Dividend Abnormal Return in Indonesian Bank Stocks (`post-exdiv-idx-banks-suliska-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Perbedaan Reaksi Investor Dan Harga Saham Pada Saat Sebelum Dan Sesudah Pembagian Dividen (Gita Suliska, Ronald N Girsang, Tommy Ferdian, Keysa Zelvia Putri, 2026). https://doi.org/10.61994/equivalent.v4i2.2673
- Found by: openalex (`doi:10.61994/equivalent.v4i2.2673`); text used: open-access PDF (https://jurnal.dokicti.org/index.php/equivalent/article/download/2673/1539), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The paper is an event study whose only implied trade is to hold Indonesian bank stocks in the days after each cash-dividend ex-date. The signal needs a dividend calendar (cum and ex dates), which adjusted daily closes cannot supply, and the market is the Indonesia Stock Exchange.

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
      `python -m pipeline review post-exdiv-idx-banks-suliska-2026 --match yes` (or `--match no --note "..."`)
