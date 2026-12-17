# Technology-Factor Beta Sort (Long Low, Short High) on S&P 500 Stocks (`tech-beta-sort-ls-arfinto-2026`)

- Outcome: **failed** on 2026-12-17 (AI-generated, unverified)
- Paper: A Technology Factor in the Indonesian Cross Section: Sector Return, Beta Compression and the Price of Technology Risk, 2010 to 2025 (Erman Denny Arfinto, 2026). https://doi.org/10.47747/snfmi.v4i1.3843
- Found by: openalex (`doi:10.47747/snfmi.v4i1.3843`); text used: open-access PDF (https://journal.jis-institute.org/index.php/snfmi/article/download/3843/2608), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own test (stocks sorted on their beta to a technology-minus-market factor, high minus low) can be approximated with S&P 500 members and sector ETF prices, even though the paper itself uses Indonesian stocks from Bloomberg. The paper finds no significant premium, so this is a loose out-of-sample proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 31 month-end closes to get 30 monthly returns. Require at least 24 valid returns per stock. Ignore XLK and SPY columns when ranking, and exclude them from the quintiles. If fewer than 50 stocks qualify, hold no positions. Use the numpy least-squares solution for the regression.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 700 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tech-beta-sort-ls-arfinto-2026 --match yes` (or `--match no --note "..."`)
