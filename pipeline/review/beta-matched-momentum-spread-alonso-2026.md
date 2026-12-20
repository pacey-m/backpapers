# Momentum Winners Against a Beta-Matched Benchmark Portfolio (`beta-matched-momentum-spread-alonso-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Low Risk, Momentum and the Choice of Benchmark (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.25396173
- Found by: openalex (`doi:10.5281/zenodo.25396173`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a winner-minus-beta-matched-comparison momentum spread, which can be built from S&P 500 daily prices with a long-short design. Details are filled in with standard choices and flagged as low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Number of names per leg = max(1, round(0.1 * N valid stocks)). Winners are the top-ranked by momentum; the pool is stocks ranked in the bottom 70%. If fewer valid stocks than 20, return no change. Beta is cov(r_i, r_m)/var(r_m) on daily simple returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-matched-momentum-spread-alonso-2026 --match yes` (or `--match no --note "..."`)
