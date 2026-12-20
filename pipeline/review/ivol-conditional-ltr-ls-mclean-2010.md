# Long-Term Reversal Within High Idiosyncratic Risk Stocks (`ivol-conditional-ltr-ls-mclean-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Idiosyncratic Risk, Long-Term Reversal, and Momentum (R. David McLean, 2010). https://doi.org/10.1017/s0022109010000311
- Found by: openalex (`doi:10.1017/s0022109010000311`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes long-term reversal that is concentrated in high idiosyncratic-risk stocks; this can be implemented with daily prices of S&P 500 members as a long-short double sort.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Window needs about 480 sessions of history. Use returns from closes at t-480 to t-120. Drop stocks with NaN in the needed windows. Market proxy: mean of daily returns across the available columns. Weights must sum to zero net.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ivol-conditional-ltr-ls-mclean-2010 --match yes` (or `--match no --note "..."`)
