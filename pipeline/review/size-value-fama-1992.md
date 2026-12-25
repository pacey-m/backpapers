# Size and Value: Small-Cap Value minus Large-Cap Growth (`size-value-fama-1992`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Cross-Section of Expected Stock Returns (Eugene F. Fama, Kenneth R. French, 1992). https://doi.org/10.1111/j.1540-6261.1992.tb04398.x
- Found by: openalex (`doi:10.2307/2329112`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.1992.tb04398.x)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The firm-level size and book-to-market sorts need accounting and share-count data, but long small-cap value and short large-cap growth ETFs give a tradable proxy for the paper's two effects. Only the abstract was available, so this is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static target weights {IWN: +1.0, IWF: -1.0} on every monthly decision date, with no warm-up beyond one price. The gross exposure is exactly 2.0, the engine limit, so do not exceed it through rounding.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review size-value-fama-1992 --match yes` (or `--match no --note "..."`)
