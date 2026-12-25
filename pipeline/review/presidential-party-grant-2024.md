# Presidential Party Stock-Bond Switching (`presidential-party-grant-2024`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Presidential Elections and Asset Returns: An Update and Extension for Active Investors (James L. Grant, Emery A. Trahan, 2024). https://doi.org/10.3905/jwm.2024.1.248
- Found by: openalex (`doi:10.3905/jwm.2024.1.248`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract links stock, bond and T-bill returns to the President's party, which is a public calendar signal that can be traded with liquid ETFs. The exact switching rule is our own assumption, because only the abstract is available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take the decision date (last row of the price window) and compare it with the fixed inauguration dates; a date on or after a changeover date belongs to the new President. For dates on or after 2029-01-20 the winner is unknown: keep applying the last table entry (Republican) and leave a comment saying the table needs updating. Issue the target weights on the first call as well as on every later month-end. No lookback or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review presidential-party-grant-2024 --match yes` (or `--match no --note "..."`)
