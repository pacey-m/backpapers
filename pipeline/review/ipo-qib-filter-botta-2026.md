# Indian IPOs Filtered by Institutional Demand with an Early Exit (`ipo-qib-filter-botta-2026`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Pre-Listing Demand Asymmetries, Institutional Certification and Post-Listing Mean Reversion in Indian Main Board IPOs (2024–2026): Empirical Evidence and Brokerage Microstructure Insights (botta ashok, Shaik Nazeema, 2026). https://doi.org/10.51244/ijrsi.2026.1312000281
- Found by: openalex (`doi:10.51244/ijrsi.2026.1312000281`); text used: full text (https://rsisinternational.org/journals/ijrsi/uploads/vol13-iss12-pg3811-3823-202612_pdf.pdf), read in memory, references and proofs removed (10,147 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper suggests a tradable IPO rule (subscribe only when institutional demand is high, exit early), but its signal is the book-building subscription multiple of each Indian IPO, which daily price data does not contain.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ipo-qib-filter-botta-2026 --match yes` (or `--match no --note "..."`)
