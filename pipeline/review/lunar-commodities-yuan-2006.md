# Lunar Cycle on Commodity Futures (`lunar-commodities-yuan-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Are investors moonstruck? Lunar phases and stock returns (Kathy Zhichao Yuan, Lu Zheng, Qiaoqiao Zhu, 2006). https://doi.org/10.1016/j.jempfin.2005.06.001
- Found by: openalex (`doi:10.1016/j.jempfin.2005.06.001#lunar-cycle-on-commodity-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0927539805000691)
- One of several strategies in this paper: Lunar cycle on commodity futures: Apply the same new-moon-long, full-moon-short rule, with daily decisions, to an equal-weighted basket of commodity futures: GC=F, SI=F, HG=F, CL=F, NG=F, ZC=F, ZS=F, ZW=F, LE=F and HE=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The lunar-phase signal depends only on calendar dates, and all ten commodity futures are available, so it can be tested directly. It applies the paper's stock-market rule to a different asset class, so its returns should differ from the main stock entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the target date as the decision date plus pandas.offsets.BDay(2), normalised to midnight, then add 12 hours. Full-moon period if abs(age - 29.530588853/2) <= 7.5. Use Python's modulo so that the age is non-negative. Determine the current side from the sign of the existing positions (for example the sum of current weights). If there are no positions, set the targets. If the side is unchanged, return 'no change' so that drifted weights are not traded back daily. N counts the instruments with a non-NaN close on the decision date; if none, hold nothing. No price lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lunar-commodities-yuan-2006 --match yes` (or `--match no --note "..."`)
