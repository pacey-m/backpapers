# Systematic Default Risk Exposure Long-Short (credit beta proxy) (`systematic-default-beta-ls-anginer-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Is There a Distress Risk Anomaly? Pricing of Systematic Default Risk in the Cross-section of Equity Returns (Deniz Anginer, Çelim Yıldızhan, 2017). https://doi.org/10.1093/rof/rfx044
- Found by: openalex (`doi:10.1093/rof/rfx044`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it gives a tradable idea: sort stocks by exposure to systematic default risk and go long high exposure. A price-based proxy is the stock's beta to a credit-spread factor (HYG minus IEF), computed on S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with too many NaNs. Use np.linalg.lstsq on aligned returns. HYG, IEF and SPY must always have weight 0. If fewer than 50 stocks are valid, return all zeros. Quintile size is floor(n/5).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review systematic-default-beta-ls-anginer-2017 --match yes` (or `--match no --note "..."`)
