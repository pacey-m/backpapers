# Tactical Asset Allocation with a 12-Month Trend Filter (`tactical-allocation-thompson-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Why Tactical Asset Allocation? (Brad H. Thompson, 2016). https://doi.org/10.3905/jii.2016.7.3.096
- Found by: openalex (`doi:10.3905/jii.2016.7.3.096`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The article is a practitioner argument for tactical allocation and its abstract states no exact rule, but the idea (step out of asset classes in extended declines) can be tested with a standard trend signal on ETFs. It is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily history by taking the last available session of each calendar month; the decision date is the latest one. The return needs 13 month-end points. Sum the SHY weight from all failing slices into one entry. A tie counts as failing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tactical-allocation-thompson-2016 --match yes` (or `--match no --note "..."`)
