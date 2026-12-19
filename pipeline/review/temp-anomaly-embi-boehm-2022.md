# Temperature Anomaly Tilt on Emerging-Market Sovereign Bonds (`temp-anomaly-embi-boehm-2022`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Physical climate change and the sovereign risk of emerging economies (Hannes Böhm, 2022). https://doi.org/10.1186/s40008-022-00284-6
- Found by: openalex (`doi:10.1186/s40008-022-00284-6`); text used: open-access PDF (https://journalofeconomicstructures.springeropen.com/counter/pdf/10.1186/s40008-022-00284-6), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a panel regression, not a trading rule, but it implies a tradable idea: underweight emerging-market sovereign bonds in warm countries when their temperature anomaly is high. That signal needs gridded monthly temperature data (CRU) and country-level EMBI returns, and neither is available as free Yahoo daily prices.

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
      `python -m pipeline review temp-anomaly-embi-boehm-2022 --match yes` (or `--match no --note "..."`)
