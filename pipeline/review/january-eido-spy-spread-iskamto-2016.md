# Beginning-of-Month Effect in Indonesian Equities (`january-eido-spy-spread-iskamto-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Anomaly Pasar Pada Bursa Efek Indonesia (Dedi Iskamto, 2016). https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945
- Found by: openalex (`title:anomaly pasar pada bursa efek indonesia`); text used: full text (https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests two calendar effects on Indonesia's LQ45 index, and its monthly effect (first 10 trading days of the month against the rest) can be traded with daily prices of an Indonesia ETF. The body never tests a January effect or a spread against US equities, so the earlier entry was wrong.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Methodology, Populasi dan Sampel, p. 391-392); our own choice: EIDO as proxy; long-or-cash weights
- Rule 2: found in the paper (Definisi Operasional, p. 392); our own choice: NYSE sessions
- Rule 3: found in the paper (Tinjauan Pustaka, p. 391); our own choice: Holding the market in the window and cash otherwise
- Rule 4: our own choice: Execution timing for the engine's next-close fills

## Notes from extraction to coding
k comes from the price history: count the index dates in the same year and month as t. r must be computed from the calendar, not from future data: count the weekdays after t in the same month, excluding NYSE holidays that can fall near a month end, namely Good Friday (compute Easter) and Memorial Day (last Monday of May). New Year's Day falling on a Saturday does not close 31 December. Excluding the other regular NYSE holidays as well is harmless. Return an explicit target (1.0 or 0.0) every day. The first decision follows the same formula.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-eido-spy-spread-iskamto-2016 --match yes` (or `--match no --note "..."`)
