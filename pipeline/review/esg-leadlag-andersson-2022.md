# ESG Equity Returns as a Lead Signal for Commodities and Currencies (`esg-leadlag-andersson-2022`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: ESG investment: What do we learn from its interaction with stock, currency and commodity markets? (Emil Andersson, Mahim Hoque, Md. Lutfur Rahman, Gazi Salah Uddin, Ranadeva Jayasekera, 2022). https://doi.org/10.1002/ijfe.2341
- Found by: openalex (`doi:10.1002/ijfe.2341`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a causality study, but its finding that ESG equity returns lead currency and commodity returns, mostly at short horizons, can be tested as a weekly lead-lag signal on liquid ETFs. Only the abstract was available. The year is set to 2022, the later candidate for journal-issue publication (online December 2020).

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily closes by calendar week (Friday-ending) and take the last close in each; the current week's last session is the decision date. Regress only on rows where r_i(w), r_i(w-1) and r_SUSA(w-1) are all present, and require all 104; otherwise set that ETF's weight to 0. Use numpy.linalg.lstsq. Always return SUSA with weight 0. Treat |f_i| < 1e-12 as zero. No data after the decision date may be used: the last regression row is w = t, with regressors from week t-1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review esg-leadlag-andersson-2022 --match yes` (or `--match no --note "..."`)
