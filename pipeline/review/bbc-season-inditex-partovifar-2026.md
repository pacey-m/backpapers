# Inditex Spanish Wedding-Season (April-June) Premium (`bbc-season-inditex-partovifar-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: The Price of Calm: supply-chain proximity, seasonality and risk in listed fashion retail. A pre-registered test of a business narrative. (Michael Arman Partovifar, 2026). https://doi.org/10.5281/zenodo.24635861
- Found by: openalex (`doi:10.5281/zenodo.24635861`); text used: open-access PDF (https://zenodo.org/records/24658066/files/The_Price_of_Calm_thesis.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper's first hypothesis (H1) is a tradable calendar rule: Inditex earns a premium over the Spanish market during April-June, the temporada BBC. It can be tested with daily Yahoo closes for ITX.MC and a Spain ETF hedge. The paper itself finds that the premium does not survive stricter tests or its out-of-sample period, which is exactly what this library is meant to check.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio is reported. Section 5.1 gives an April-June excess return of +13.5 bps/day over the IBEX for 2021-2024. Section 5.4 gives -6.3 bps/day out of sample for 2025-2026.

## Notes from extraction to coding
Use month-end rebalancing. A month's target is non-zero only when the decision date falls in March, April or May (month numbers 3, 4, 5); in every other month the targets are zero. ITX.MC trades in Madrid: if its price is missing on an NYSE session, use the last available close (forward-fill). The first decision needs no lookback, so the strategy is active from the first March month-end in the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bbc-season-inditex-partovifar-2026 --match yes` (or `--match no --note "..."`)
