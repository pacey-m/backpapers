# Extremum-Based MACD Signal Rule on Equity ETFs (`extremum-macd-etf-park-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Transaction Cost Efficiency of Extremum-Based MACD Signal Rules (Jaesung James Park, Jonghyun Moon, Hyomin Lee, HyeIn Yu, Hyebin Jeong, Minseo Choi, Hyeseong Hwang, 2026). https://doi.org/10.17287/kbr.2026.30.4.297
- Found by: openalex (`doi:10.17287/kbr.2026.30.4.297`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a long-only MACD timing rule with an extremum-based signal that can be computed from daily closes. Since only the abstract is available, the exact extremum definition is assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute EMAs with pandas ewm(span=, adjust=False). Keep per-ticker state by replaying signals through the history window. If fewer than 30 closes are available, hold flat. The weight is 1/6 for each long ETF, and the sum of weights is at most 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review extremum-macd-etf-park-2026 --match yes` (or `--match no --note "..."`)
