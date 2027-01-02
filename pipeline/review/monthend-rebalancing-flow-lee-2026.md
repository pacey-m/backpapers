# Month-End Rebalancing Flow: Equities versus Bonds (`monthend-rebalancing-flow-lee-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Two Frequencies of Institutional Friction: Path-Efficient Cross-Asset Momentum and Month-End Rebalancing Flows (Juhan Lee, 2026). https://doi.org/10.5281/zenodo.25828536
- Found by: openalex (`doi:10.5281/zenodo.25828536#month-end-rebalancing-flow-alone-merf`); text used: full text (https://zenodo.org/records/25828537/files/quantpedia_2027_paper.pdf), read in memory, references and proofs removed (3,636 characters)
- One of several strategies in this paper: Month-End Rebalancing Flow alone (MERF): Over the last five sessions of each month, long the lagging and short the leading basket of equities (SPY, IWM, EFA, EEM) versus bonds (TLT, IEF, LQD), sized by -tanh(month-to-date gap / 0.04) with inverse-volatility legs; flat the rest of the month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the standalone month-end rebalancing trade in full and reports its result (Pillar2_MERF), using seven long-lived US ETFs. The only forced change is that the drift signal is read one session earlier, so that the trade still fills at the paper's entry close.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.79, annual return: 0.0493, annual vol: 0.0419
- Where: Table 2, Panel B, row Pillar2_MERF (Push T-4..T), full sample 2007-2026, net of 5 bps one-way costs and 30 bps/yr short borrow. Sharpe is on excess returns over T-bills (in-sample 0.77, out-of-sample 0.85); the CAGR includes T-bill yield on collateral.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2)
- Rule 2: found in the paper (Section 4.2, step 1); our own choice: Signal read at T-6 instead of T-5, forced by next-close execution.
- Rule 3: found in the paper (Section 4.2, step 1)
- Rule 4: found in the paper (Section 4.1); our own choice: Sample standard deviation; applying the 4% floor to this sleeve.
- Rule 5: found in the paper (Section 4.2, step 2)
- Rule 6: found in the paper (Section 4.2, step 2)
- Rule 7: found in the paper (Section 4.5, Algorithm 1 and Section 3.2)
- Rule 8: found in the paper (Section 4.2, step 3)

## Notes from extraction to coding
To count the sessions left in the month, build the NYSE calendar deterministically, not from future data. Take the weekdays after the decision date in the same calendar month and remove NYSE holidays: New Year's Day (Sunday moves to Monday; a Saturday New Year is not observed on the preceding Friday), Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the usual Saturday-to-Friday and Sunday-to-Monday observance. Also remove the one-off closures 2018-12-05 and 2025-01-09. Let k be the number of sessions left after the decision date. k == 6: compute and return the new weights. k from 2 to 5: return 'no change'. k <= 1 or k >= 7: return all zeros. The month-to-date returns start with the first session of the month measured from the previous month's last close. The 60 returns include the decision date's return. If the history is shorter than 61 closes, stay in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monthend-rebalancing-flow-lee-2026 --match yes` (or `--match no --note "..."`)
