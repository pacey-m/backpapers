# Low-ESG-Risk Equities Against the Market in High-Uncertainty Periods (`esg-crisis-ferriani-2020`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: ESG risks in times of Covid-19 (Fabrizio Ferriani, Filippo Natoli, 2020). https://doi.org/10.1080/13504851.2020.1830932
- Found by: openalex (`doi:10.1080/13504851.2020.1830932`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies fund flows rather than a trading rule, but its finding (investors favoured low-ESG-risk funds when uncertainty spiked) gives a testable long-short idea using long-lived ESG ETFs, SPY and the VIX. It is a loose, low-confidence derivation.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe includes ^VIX for the signal only; its weight is always 0. Use the latest available VIX close on or before the decision date; if it is missing (NaN) entirely, return all zeros. Return the full target weights on every weekly call, including zeros when the signal is off.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review esg-crisis-ferriani-2020 --match yes` (or `--match no --note "..."`)
