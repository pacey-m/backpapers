# Price-Move Momentum on Kalshi Event Contracts, Held to Settlement (`kalshi-contract-momentum-bixhili-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: The Efficiency Trap, Revisited: Return Units, Settlement Outcomes, and the Absence of a Repeatable Edge in 420 Kalshi Contracts (Cristina Bixhili, 2026). https://doi.org/10.5281/zenodo.24636251
- Found by: openalex (`doi:10.5281/zenodo.24636251`); text used: full text (https://zenodo.org/records/24636252/files/Kalshi_V3_Zenodo_Bixhili%20PRONTO%20.pdf), read in memory, references and proofs removed (1,578 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states a tradable rule on Kalshi event contracts, but both its signal and its payoff need those contracts' daily price histories and settlement records, which our data does not hold. No ETF, futures, currency or crypto price is a proxy for them.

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
      `python -m pipeline review kalshi-contract-momentum-bixhili-2026 --match yes` (or `--match no --note "..."`)
