# Annual Winner-Loser Quintile Momentum across Futures Markets (`annual-quintile-momentum-futures-aslan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Borsa İstanbul Hisse Senedi Piyasasında Momentum ve Zıtlık Stratejilerinin Kriz Dönemlerinde İncelenmesi (Sevde ASLAN, Özge Sezgin Alp, 2026). https://doi.org/10.20491/isarder.2026.2331
- Found by: openalex (`doi:10.20491/isarder.2026.2331#annual-quintile-momentum-across-futures-markets`); text used: full text (https://isarder.org/index.php/isarder/article/download/2718/2636), read in memory
- One of several strategies in this paper: Annual quintile momentum across futures markets: At each December month-end, rank futures on equity indices, Treasuries, energy, metals, grains, livestock and currencies (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F and others) on the sum of their past 12 monthly returns. Go long the top 20% and short the bottom 20% in equal weights and hold for 12 months.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a 12-month formation, 12-month test, top 20% versus bottom 20% winner-loser rule on calendar-year windows. It only needs past prices, so the same rule can be applied unchanged to a cross-section of futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 3014); our own choice: Futures universe instead of BIST 100 stocks; eligibility by having all 13 month-end prices.
- Rule 2: found in the paper (Section 4, p. 3018, and Table 3)
- Rule 3: found in the paper (Section 3.2, p. 3016); our own choice: Dropping the market adjustment, which leaves the ranking unchanged.
- Rule 4: found in the paper (Section 3.1, p. 3015); our own choice: Rounding of the group size.
- Rule 5: found in the paper (Section 2.2, p. 3013); our own choice: 100% of NAV in each leg.
- Rule 6: found in the paper (Section 4, p. 3018); our own choice: Monthly reset to equal weights.

## Notes from extraction to coding
Stateless implementation: at each month-end, take the month-end closes (last available session of each calendar month) from the history. Find the latest December month-end that is not after the decision date; the current date counts if its month is December, since monthly decisions fall on the last session of the month. Compute 12 monthly returns from the 13 month-end closes ending there; about 700 sessions of history is enough. Prices are back-adjusted, so use only return ratios. Break score ties by instrument order. n = int(math.floor(0.2*N + 0.5)); if n is 0, return all zeros. If a selected market has no current price, give it weight 0 and leave the other weights unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review annual-quintile-momentum-futures-aslan-2026 --match yes` (or `--match no --note "..."`)
