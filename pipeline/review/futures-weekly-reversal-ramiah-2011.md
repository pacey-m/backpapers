# Weekly Cross-Asset Futures Reversal (`futures-weekly-reversal-ramiah-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Hot and Cold Strategies: Australian Evidence (Vikash Ramiah, Tafadzwa Mugwagwa, Tony Naughton, 2011). https://doi.org/10.1142/s0219091511002251
- Found by: openalex (`doi:10.1142/s0219091511002251#weekly-cross-asset-futures-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Weekly cross-asset futures reversal: At each week-end, rank futures across equity indices, Treasuries, energy, metals, grains, livestock and currencies (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F) by their past one-week return scaled by volatility. Buy the weakest third and short the strongest third, rebalancing weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's contrarian idea (buy recent losers, short recent winners) can be tested on weekly data with a cross-asset futures universe. It is distinct from the stock-based main entry because it trades different markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Get the previous week's close by taking the last row whose ISO (year, week) differs from that of the decision date; this handles holiday-shortened weeks. Compute daily returns with pct_change without forward-filling across long gaps, and take the last 60 non-missing returns. Break ties in score by the instrument's order in the list, using a stable sort. Every instrument in the universe must get a weight (0 if not selected).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-weekly-reversal-ramiah-2011 --match yes` (or `--match no --note "..."`)
