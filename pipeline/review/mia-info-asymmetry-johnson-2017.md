# Multimarket Information Asymmetry (MIA) Conditioned Price-Pressure Strategy (`mia-info-asymmetry-johnson-2017`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: A Simple Multimarket Measure of Information Asymmetry (Travis L. Johnson, Eric C. So, 2017). https://doi.org/10.1287/mnsc.2016.2608
- Found by: openalex (`doi:10.1287/mnsc.2016.2608`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, the multimarket information asymmetry measure (MIA), is built from abnormal unsigned option and stock volume. The engine has no option volume or stock volume data, so the signal cannot be computed, even approximately.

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
      `python -m pipeline review mia-info-asymmetry-johnson-2017 --match yes` (or `--match no --note "..."`)
