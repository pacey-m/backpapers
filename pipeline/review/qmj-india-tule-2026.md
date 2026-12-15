# Quality Minus Junk in India (`qmj-india-tule-2026`)

- Outcome: **not_replicable** on 2026-12-15 (AI-generated, unverified)
- Paper: Quality Minus Junk Factor in India (Hrishikesh Tule, Yash Ashok Kumar Patel, 2026). https://doi.org/10.2139/ssrn.7781778
- Found by: ssrn (`doi:10.2139/ssrn.7781778`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The quality score is built from accounting data (profitability, growth and safety measures) taken from the CMIE Prowess database of Indian company accounts. No free daily price series can supply or approximate this, and Indian stocks are outside the engine's universe.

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
      `python -m pipeline review qmj-india-tule-2026 --match yes` (or `--match no --note "..."`)
