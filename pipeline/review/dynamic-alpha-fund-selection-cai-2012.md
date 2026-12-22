# Hedge Fund Selection by Dynamic Alpha Predictability (`dynamic-alpha-fund-selection-cai-2012`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: On the Dynamics of Hedge Fund Strategies (Li Cai, Bing Liang, 2012). https://doi.org/10.3905/jai.2012.14.4.051
- Found by: openalex (`doi:10.3905/jai.2012.14.4.051`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy selects hedge funds using dynamic alpha/beta estimates fitted to fund-level return histories (1994-2008), which free daily price series cannot supply. The abstract gives no price-based signal that could be tested instead.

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
      `python -m pipeline review dynamic-alpha-fund-selection-cai-2012 --match yes` (or `--match no --note "..."`)
