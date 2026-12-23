# StochLOB: Heavy-Tailed Score Matching for LOB Trend Prediction (`stochlob-heavytail-lob-abolghasemi-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: StochLOB: Heavy-Tailed Score Matching for Robust Limit Order Book Trend Prediction (Arshia Abolghasemi, Seyed Reza Tavakoli, Parsa Naderi, Nazanin Mirzaei, Behrad Jahani, Saba Yousefzadeh, Tahereh Javaheri, Mohammad Hosein Rohban, Gholamali Aminian, Ali Habibnia, 2026). https://arxiv.org/abs/2610.21081
- Found by: arxiv (`arxiv:2610.21081`); text used: arXiv HTML (https://arxiv.org/html/2610.21081)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy depends on a neural classifier trained on 10-second limit order book data (order-flow imbalance at 20 levels), and a Chinese A-share intraday and tick-level dataset. No free daily or 1-minute price series can supply this signal, even approximately.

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
      `python -m pipeline review stochlob-heavytail-lob-abolghasemi-2026 --match yes` (or `--match no --note "..."`)
