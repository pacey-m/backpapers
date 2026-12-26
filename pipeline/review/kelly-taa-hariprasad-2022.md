# Kelly Criterion Tactical Allocation in Indian Equity ETFs (`kelly-taa-hariprasad-2022`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Tactical Asset Allocation in Stock Indices: A Kelly Criterion–Based Approach (B. Hariprasad, Sony Thomas, 2022). https://doi.org/10.3905/jwm.2022.1.184
- Found by: openalex (`doi:10.3905/jwm.2022.1.184`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a Kelly-criterion rule for timing exposure to Indian stock index funds and ETFs, which needs only daily prices. US-listed India ETFs can proxy the market, with the unstated details filled by standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from a price frame aligned on common dates, dropping rows where the ETF or BIL is missing (253 closes give 252 returns). Use ddof=1 for the variance. Evaluate each ETF independently and always return a weight of 0 for BIL. Because f is capped at 1, the total weight never exceeds 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review kelly-taa-hariprasad-2022 --match yes` (or `--match no --note "..."`)
