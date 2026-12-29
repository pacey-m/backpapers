# CSI 300 Moving-Average Crossover Trend Following (ASHR) (`ma-crossover-csi300-ashr-xiao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Qualitative Comparison of Trend Following and Mean Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in Different Market State (肖丽恒, 2026). https://doi.org/10.61173/fe11342
- Found by: openalex (`doi:10.61173/fe11342#ma-crossover-trend-on-csi-300-etf`); text used: full text (https://fe.deanfrancis.press/article/download/1218/1220), read in memory, references and proofs removed (1,955 characters)
- One of several strategies in this paper: MA crossover trend on CSI 300 ETF: Long ASHR when the 20-day SMA is above the 60-day SMA, otherwise flat, evaluated daily; the paper's trend-following counterpart.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's trend-following strategy is a long-or-flat moving-average crossover on the CSI 300 that needs only daily closes, so it can be tested on a CSI 300 ETF. The paper gives no window lengths, so those are our choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.071, annual return: -0.0065, annual vol: 0.0909
- Where: Table 1 (full-sample performance), row 'Trend': moving-average crossover on the CSI 300 Index, January 2020 to June 2026, without transaction costs; window lengths not stated.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: ASHR as the proxy for the index, and daily evaluation
- Rule 2: found in the paper (Section 3.2, Trend-Following Strategy, eq. (1)); our own choice: The 20- and 60-session window lengths; the paper gives none
- Rule 3: found in the paper (Section 3.2, eq. (2)); our own choice: Full 100% weight when long
- Rule 4: found in the paper (Section 3.2, after eq. (2)); our own choice: Handling of ties and of too little history

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules apply no regime filter, so the crossover can be long in bear markets. The paper reports the trend strategy never holds a position there (Table 2 all zeros, section 4.2.2). Force weight 0 when price is below its 250-day average (paper says EMA) and that average is falling. (the paper: "The trend following strategy does not do anything during these periods")

## Notes from extraction to coding
Use plain rolling means of the adjusted closes (not exponential). Return a full target each day: {ASHR: 1.0} if SMA20 > SMA60, else {ASHR: 0.0}. Drop NaN closes before averaging, and return zero weight if fewer than 60 valid closes exist. Do not add a 250-day regime filter: the paper uses its market regimes only to break down results.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-crossover-csi300-ashr-xiao-2026 --match yes` (or `--match no --note "..."`)
