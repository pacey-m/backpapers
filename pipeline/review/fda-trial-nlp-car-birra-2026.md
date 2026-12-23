# NLP Sentiment of FDA Clinical Trial Announcements and Mid-Cap Biotech Abnormal Returns (`fda-trial-nlp-car-birra-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Natural Language Processing of FDA Clinical Trial Announcements: Measuring Information Asymmetry and Abnormal Stock Returns in Mid-Cap Biotech (2018–2025) (Ishant Birra, 2026). https://doi.org/10.5281/zenodo.25470197
- Found by: openalex (`doi:10.5281/zenodo.25470197`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signals are FinBERT and PubMedBERT scores, a hedging lexicon and readability scores computed on 8-K, ClinicalTrials.gov and FDA texts. No free daily price series can supply or approximate these. The abstract gives no concrete trading rule, only an event-study framework.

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
      `python -m pipeline review fda-trial-nlp-car-birra-2026 --match yes` (or `--match no --note "..."`)
