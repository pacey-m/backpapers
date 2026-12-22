# Disposition-Effect Momentum in Retail-Heavy Stocks (price proxy) (`disposition-momentum-retail-proxy-hur-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Momentum and the Disposition Effect: The Role of Individual Investors (Jungshik Hur, Mahesh Pritamani, Vivek Sharma, 2010). https://doi.org/10.1111/j.1755-053x.2010.01107.x
- Found by: openalex (`doi:10.1111/j.1755-053x.2010.01107.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. A price-only proxy can be built: a capital-gains-overhang momentum sort on S&P 500 stocks, restricted to high-volatility stocks as a stand-in for heavy individual-investor presence. The test is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 250 most recent closes of each stock. Skip stocks with NaNs in that window. After the volatility filter, if fewer than 25 stocks remain, return no change. Quintiles are by count (floor(n/5), at least 1).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review disposition-momentum-retail-proxy-hur-2010 --match yes` (or `--match no --note "..."`)
