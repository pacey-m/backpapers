# UK Equity Momentum Timed by Geopolitical Risk (`gpr-timed-momentum-uk-campbell-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: When Does Momentum Thrive? Business Cycles, Geopolitical Risk, and over 150 Years of UK Equity Returns (Gareth Campbell, Minyou Fan, Jiadong Liu, Le Zheng, 2026). https://doi.org/10.2139/ssrn.7691978
- Found by: ssrn (`doi:10.2139/ssrn.7691978`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's contribution is timing UK equity momentum with the Caldara-Iacoviello geopolitical risk (GPR) index and business-cycle indicators. GPR is built from counts of newspaper articles, and recession dating is macro data, so no free daily price series can supply the conditioning signal. Plain momentum alone would duplicate existing library entries.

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
      `python -m pipeline review gpr-timed-momentum-uk-campbell-2026 --match yes` (or `--match no --note "..."`)
