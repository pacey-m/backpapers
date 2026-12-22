# Short the Dollar During Uncertainty Spikes (`uncertainty-spike-short-usd-kalemli-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Global Trade, Tariff Uncertainty, and the US Dollar (Ṣebnem Kalemli‐Özcan, Can Soylu, Muhammed Ali Yıldırım, 2026). https://doi.org/10.1257/pandp.20261039
- Found by: openalex (`doi:10.1257/pandp.20261039`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a macro model, but its empirical claim (tariff and policy uncertainty spikes coincide with USD depreciation) can be tested as a dollar-short rule triggered by a price-based uncertainty proxy. Only the abstract was available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align UUP and ^VIX dates and drop rows where either is missing. Start only once 60 VIX observations exist. Hold state between days: return no change while short and ratio >= 1.05. VIX weight must be 0 always.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review uncertainty-spike-short-usd-kalemli-2026 --match yes` (or `--match no --note "..."`)
