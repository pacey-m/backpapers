# Long-Short 20/10 Donchian Breakout on Diversified Futures (`donchian-futures-varna-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Sharpe That Forgot the Cash: Claimed versus Replicated Performance across 252 Systematic Strategies (Rajat Varna, 2026). https://doi.org/10.5281/zenodo.25781296
- Found by: openalex (`doi:10.5281/zenodo.25781296#donchian-20-10-breakout-on-futures`); text used: full text (https://zenodo.org/records/25781297/files/the-sharpe-that-forgot-the-cash-varna-2026-12-30.pdf), read in memory
- One of several strategies in this paper: Donchian 20/10 breakout on futures: The same channel breakout, long and short, applied daily across diversified futures such as CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZN=F, 6E=F and 6J=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right that the paper tests 20/10 Donchian only on Bitcoin, but that version is already in the library, so trading BTC here would duplicate it. This entry is therefore kept as a declared extension of the paper's channel lengths to futures, with the markets, short side and sizing labelled as our choices and confidence low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, table row 15 (S230): Bitcoin only); our own choice: The futures markets, the use of closes and the exclusion of today; the paper states only the 20/10 lengths, on Bitcoin
- Rule 2: found in the paper (Section 3, table row 15 (S230)); our own choice: The exact entry and exit definition
- Rule 3: our own choice: The whole short side
- Rule 4: our own choice: Flat state and same-day reversal
- Rule 5: our own choice: Equal notional sizing with no scaling, stops or filters
- Rule 6: our own choice: Trading only when a state changes

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper has no long-short Donchian strategy on diversified futures; its only 20/10 Donchian test is on Bitcoin, which is computable with the available crypto data. The entry should trade BTC 20/10 (the paper reports no short side), not nine commodity, bond and currency futures. (the paper: "BTC Donchian 20/10, Reddit (S230) | Not stated | 1.15 net 25bps since 2014")

## Notes from extraction to coding
Rebuild each market's state (+1, 0, -1) on every call by replaying the rule from flat over all the history available in the window, starting at the first session with 20 prior closes. No state needs to be stored. Use only that market's non-missing closes; if today's close is missing, keep its previous state. A market with fewer than 21 closes is flat. The series is back-adjusted, so only compare closes with each other and never use price levels otherwise.

Order of checks each session: first apply the exit for an open position (10-session channel), then apply the 20-session entry if the market is flat. This gives same-day reversal.

Return new weights when the sign of any current position differs from the target state, which also covers the first decision. Otherwise return 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review donchian-futures-varna-2026 --match yes` (or `--match no --note "..."`)
