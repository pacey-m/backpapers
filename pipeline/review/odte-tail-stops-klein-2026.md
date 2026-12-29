# Stop-Managed Selling of Far Out-of-the-Money 0DTE Options (`odte-tail-stops-klein-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Containing 0DTE Tail Risk: Stop-Managed Selling of Far Out-of-the-Money Options (Joshua Klein, 2026). https://doi.org/10.5281/zenodo.24942066
- Found by: openalex (`doi:10.5281/zenodo.24942066`); text used: full text (https://zenodo.org/records/24942067/files/Klein_2026_Containing_0DTE_Tail_Risk.pdf), read in memory, references and proofs removed (4,827 characters), cut to the first 200,000 of 205,916 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sells same-day-expiry options and depends on minute-level option quotes for strikes, credits, stops and fills, which our data does not hold. Compared with the earlier one-line description, the paper also trades Nasdaq-100 futures (NQ) options, adds four day rules for skipping and sizing, and withholds its exact parameters.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 4.28, annual return: None, annual vol: None
- Where: Section 5 table and Section 8 family table: median holdout Sharpe (July 2025 to September 2026) of the top 10 QQQ credit spreads chosen by training Sharpe from 1,080 candidates, with all four day rules, filled at bid and ask with fees. The naked QQQ top 10 is reported at 6.83.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review odte-tail-stops-klein-2026 --match yes` (or `--match no --note "..."`)
