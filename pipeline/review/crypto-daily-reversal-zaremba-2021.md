# Short-Term Daily Reversal in Cryptocurrencies (`crypto-daily-reversal-zaremba-2021`)

- Outcome: **not_replicable** on 2026-11-30 (AI-generated, unverified)
- Paper: Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets (Adam Zaremba, Mehmet Hüseyin Bilgin, Huaigang Long, Aleksander R. Mercik, Jan Jakub Szczygielski, 2021). https://doi.org/10.1016/j.irfa.2021.101908
- Found by: openalex (`doi:10.1016/j.irfa.2021.101908`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1057521921002349/pdf)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's signal is a daily cross-sectional sort of more than 3,600 cryptocurrencies, and the reversal comes from the illiquid ones, so it needs a broad cross-section of coin prices and liquidity data. Yahoo has only Bitcoin with history before mid-2016, so no cross-section can be built, even as a loose proxy.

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
      `python -m pipeline review crypto-daily-reversal-zaremba-2021 --match yes` (or `--match no --note "..."`)
