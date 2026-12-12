# Short Indonesian Stocks Deleted or Downgraded in an MSCI Index Review (`msci-deletion-short-idx-muzaki-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Reaksi Pasar terhadap Pengumuman Hasil Peninjauan Indeks MSCI Februari 2026: Studi Abnormal Return, Trading Volume Activity, dan Net Foreign Flow pada Saham di Bursa Efek Indonesia (Muhamad Alfi Muzaki, Saksono Budi, Elit Maulida, Muhamad Langgeng Mulyadi, Intan Nur Azzahra, Ria Nuralifah, Yunita Dwi Ariyanti, 2026). https://doi.org/10.37531/mirai.v12i1.12977
- Found by: openalex (`doi:10.37531/mirai.v12i1.12977`); text used: open-access PDF (https://journal.stieamkop.ac.id/index.php/mirai/article/download/12977/7050), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The only tradable idea in this event study is to short stocks that MSCI announces it will delete or downgrade, against the market. That signal needs MSCI index-review announcement lists and Indonesian stock data, which no free daily price series provides.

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
      `python -m pipeline review msci-deletion-short-idx-muzaki-2026 --match yes` (or `--match no --note "..."`)
