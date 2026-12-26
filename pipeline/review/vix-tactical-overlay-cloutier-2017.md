# VIX-Triggered Tactical Asset Allocation Overlay (`vix-tactical-overlay-cloutier-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A tactical asset allocation strategy that exploits variations in VIX (Richard Cloutier, Arsen M. Djatej, Dean Kiefer, 2017). https://doi.org/10.21511/imfi.14(1).2017.03
- Found by: openalex (`doi:10.21511/imfi.14(1).2017.03`); text used: abstract only (open-access PDF: GET https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/8569/imfi_2017_01_Cloutier.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is the daily VIX close and the asset classes can be represented by liquid ETFs, so the idea is testable. Only the abstract is available, so the asset list, VIX triggers and tilt sizes are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the regime from the last non-NaN ^VIX value at or before the decision date, and the previous regime from the value one session earlier. Return target weights when the two differ. Also return them when the regime is non-neutral but the strategy holds no positions, or holds positions of the opposite sign (this covers the first decision). Otherwise return 'no change', so positions drift between regime changes. On a switch to neutral, return all-zero weights. If ^VIX has no data, return 'no change'. ^VIX weight must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-tactical-overlay-cloutier-2017 --match yes` (or `--match no --note "..."`)
