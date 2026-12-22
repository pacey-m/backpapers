# Below-Average Temperature and UK Dividend Policy Signal (`temperature-dividend-uk-hasan-2024`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: The Impact of Climate Change on Dividend Policy in the UK Stock Market (Fakhrul Hasan, 2024). https://doi.org/10.1504/ijmfa.2024.135355
- Found by: openalex (`doi:10.1504/ijmfa.2024.135355`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper links seasonal temperature anomalies to UK dividend changes and returns, but the signal needs weather and dividend data, which no Yahoo daily price series carries. The abstract gives no price-based trading rule.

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
      `python -m pipeline review temperature-dividend-uk-hasan-2024 --match yes` (or `--match no --note "..."`)
