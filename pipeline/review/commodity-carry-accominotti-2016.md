# Commodity Futures Carry: Long Backwardation, Short Contango (`commodity-carry-accominotti-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589#commodity-futures-carry`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: Commodity futures carry: The same carry idea on a different asset class: each month-end, rank commodity futures (CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F) by annualised roll yield, go long the most backwardated third and short the least backwardated third with equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's carry rule can be applied to commodity futures, using the roll yield the engine provides, as a long-short cross-sectional test. It is a different asset class from the currency carry in the main entry, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's annualised roll yield for each future as of the decision date. Break ties by the order of the instrument list, using a stable sort, so results are deterministic. The long and short sets cannot overlap because k = N // 3. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example, scale by 0.999999 if needed). On the first month-end with data, trade normally. No price history is needed beyond the current date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-carry-accominotti-2016 --match yes` (or `--match no --note "..."`)
