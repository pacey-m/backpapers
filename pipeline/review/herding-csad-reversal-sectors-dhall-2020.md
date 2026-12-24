# Sector Herding (CSAD) Dip-Buying on SPY (`herding-csad-reversal-sectors-dhall-2020`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: The COVID-19 Pandemic and Herding Behaviour: Evidence from India’s Stock Market (Rosy Dhall, Bhanwar Singh, 2020). https://doi.org/10.1177/0976399620964635
- Found by: openalex (`doi:10.1177/0976399620964635`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper measures herding with the Chang et al. CSAD regression, which only needs daily closes. Only the abstract is available and it gives no trading rule, so I derived a testable herding-reversal rule on US sector ETFs, with low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 251 sessions of history before the first signal. If the OLS fit is degenerate or pred_t <= 0, there is no signal. Track the entry date to count the 5-session hold. Weights are 1.0 SPY or 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review herding-csad-reversal-sectors-dhall-2020 --match yes` (or `--match no --note "..."`)
