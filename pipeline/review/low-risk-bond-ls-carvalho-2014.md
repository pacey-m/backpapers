# Low-Risk Anomaly in Bond ETFs (Long Low-Vol, Short High-Vol) (`low-risk-bond-ls-carvalho-2014`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Low-Risk Anomalies in Global Fixed Income: Evidence from Major Broad Markets (Raul Leote de Carvalho, Patrick Dugnolle, Xiao Long Lu, Pierre Moulin, 2014). https://doi.org/10.3905/jfi.2014.23.4.051
- Found by: openalex (`doi:10.3905/jfi.2014.23.4.051`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The low-risk anomaly (low-volatility bonds beat high-volatility bonds on a risk-adjusted basis) can be approximated with a long-short bond ETF sort on trailing volatility, using free daily prices. Only the abstract was available, so the details are assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop ETFs lacking 252 sessions of history on a given date. If fewer than 6 ETFs remain, hold cash. Weights use returns from daily closes; the engine handles next-session execution.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review low-risk-bond-ls-carvalho-2014 --match yes` (or `--match no --note "..."`)
