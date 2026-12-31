# Weekend Effect in Non-Equity Futures (Long Friday, Short Monday) (`weekend-futures-cinko-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Analyzing the Existence of the Day of the Week Effect in Selected Developed Country Stock Exchanges (Murat Çinko, Emin Avcı, Aslı Aybars, Mehtap Öner, 2015). https://doi.org/10.5539/ijef.v7n5p96
- Found by: openalex (`doi:10.5539/ijef.v7n5p96#weekend-effect-across-non-equity-futures`); text used: full text (https://ccsenet.org/journal/index.php/ijef/article/download/45073/25843), read in memory, references and proofs removed (10,772 characters)
- One of several strategies in this paper: Weekend effect across non-equity futures: Apply the traditional weekend pattern the paper tests (short over Monday, long over Friday, flat otherwise) with equal weights to Treasury, metal, energy, grain and currency futures (ZN=F, ZB=F, GC=F, HG=F, CL=F, ZC=F, ZS=F, 6E=F, 6J=F, 6A=F), rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests the traditional weekend pattern (negative Monday, positive Friday returns), which daily futures settlements can test unchanged on non-equity markets. The authors apply it to stock indices only and find no consistent effect, so the trading form and the portfolio are our construction.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The ten futures markets; the paper studies only stock indices.
- Rule 2: found in the paper (Section 3, p. 100); our own choice: Use of futures settlement prices.
- Rule 3: found in the paper (Section 2, p. 97); our own choice: Turning the pattern into long, short and flat positions.
- Rule 4: found in the paper (Section 3, p. 101); our own choice: Decision timing under next-close execution and the holiday handling.
- Rule 5: our own choice: Equal 10% notional weight per market.

## Notes from extraction to coding
Rule 3 means exactly: long for the Friday return, short for the Monday return, flat for Tuesday to Thursday.

Return an explicit target on every session, including all zeros on flat days; do not return 'no change'.

Build the NYSE holiday calendar deterministically, for example with pandas.tseries.holiday: New Year's Day (Sunday moves to Monday; a Saturday holiday is not observed on the preceding Friday), Martin Luther King Jr. Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022, nearest workday), Independence Day (nearest workday), Labor Day, Thanksgiving and Christmas (nearest workday). Do not use future price rows to find s1 and s2.

If a market has no price on the decision date, give it weight 0 and leave the other weights at 0.10. No lookback or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekend-futures-cinko-2015 --match yes` (or `--match no --note "..."`)
