# Value Gap Between Market and Intrinsic Value of a Stock Index (`valuegap-passos-2025`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: A Multi-agent Computational Model for the Transmission of Monetary Policy to the Intrinsic Value of Stocks (Marcelo De Oliveira Passos, Mathias Schneid Tessmann, Jean Rodrigues Venecian, Alex Pinto, 2025). https://doi.org/10.11648/j.acm.20251406.12
- Found by: openalex (`doi:10.11648/j.acm.20251406.12`); text used: open-access PDF (https://article.sciencepg.com/pdf/j.acm.20251406.12), read in memory, references and proofs removed (4,412 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's signal is the gap between a stock index's market value and a discounted cash flow value built from each constituent's financial statements and surveyed interest-rate expectations. Price data cannot supply or reasonably approximate these inputs.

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
      `python -m pipeline review valuegap-passos-2025 --match yes` (or `--match no --note "..."`)
