# 20-Day Moving Average Timing on Major Cryptocurrencies (`crypto-ma20-timing-grobys-2019`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Technical trading rules in the cryptocurrency market (Klaus Grobys, Shaker Ahmed, Niranjan Sapkota, 2019). https://doi.org/10.1016/j.frl.2019.101396
- Found by: openalex (`doi:10.1016/j.frl.2019.101396`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1544612319308852/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a 20-day moving-average timing rule on major cryptocurrencies, which can be computed from daily crypto closes. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Signal on day t close uses closes up to t; the engine fills at the next session close. Slice stays 1/11 even if few coins are on, so exposure varies from 0 to 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-ma20-timing-grobys-2019 --match yes` (or `--match no --note "..."`)
