# Cross-Sectional Factor Momentum with ETF Factor Proxies (`factor-momentum-ding-2026`)

- Outcome: **published** on 2026-12-05 (AI-generated, unverified)
- Paper: Factor Momentum Crashes: The Left Tail of Cross-Sectional Factor Momentum and Its Cost-Adjusted Robustness (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24842599
- Found by: openalex (`doi:10.5281/zenodo.24842599`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper uses a monthly cross-sectional momentum rule on factor returns: rank factors on their 12-1 month return, go long the top half and short the bottom half. US equity factors can be approximated with long-short spreads of style and factor ETFs, so the rule is testable with free daily prices. The test is only a loose proxy of the Kenneth French factors, and only the abstract is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last available close of each calendar month in the price window as the month-end price; the current decision date counts as the current month-end. Monthly factor return for A-B is (A_m/A_{m-1}-1) - (B_m/B_{m-1}-1). With month-end index m=0 for the current month-end, the score uses the monthly returns ending at m=-1 through m=-11, so the return ending at m=0 is excluded. If fewer than 13 month-end prices are available for any ETF, return all-zero weights. Break ties in the ranking deterministically by the factor order MKT, SMB, HML, RMW, MOM, LOWVOL. Net the contributions into one weight per ETF.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-momentum-ding-2026 --match yes` (or `--match no --note "..."`)
