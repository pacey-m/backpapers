# Cross-Sectional Same-Weekday Seasonality (ETF proxy of a crypto study) (`same-weekday-seasonality-long-2020`)

- Outcome: **published** on 2026-11-30 (AI-generated, unverified)
- Paper: Seasonality in the Cross-Section of Cryptocurrency Returns (Huaigang Long, Adam Zaremba, Ender Demir, Jan Jakub Szczygielski, Mikhail Vasenin, 2020). https://doi.org/10.1016/j.frl.2020.101566
- Found by: openalex (`doi:10.1016/j.frl.2020.101566`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S154461232030235X/pdf)
- Model: claude-opus-5-5
- Decision: replicate. The core signal, a cross-sectional ranking on each asset's average past return on the same weekday, needs only daily closing prices. A crypto cross-section with history back to 2016 is not available on Yahoo within the engine's limits, so the rule is tested on a proxy universe of US-listed equity sector and country ETFs, with low confidence and every assumption recorded.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Target weekday: t is a trading session. Compute target = np.busday_offset(np.datetime64(t.date()), 2, roll='forward'), which uses the default Mon-Fri weekmask with no holidays, and take pd.Timestamp(target).weekday(). Returns: prices.pct_change() per column. Do not forward-fill across missing prices; drop NaN returns per ticker. Lookback filter: index > t - pd.Timedelta(days=364) and index <= t, then keep rows whose index.weekday equals the target weekday, and take the per-ticker mean of non-NaN values. A ticker is eligible only if its close at t is not NaN and it has at least 26 non-NaN same-weekday returns in the window. Sort by mean descending, using a stable sort with tickers in alphabetical order first so ties resolve alphabetically. Set n = len(eligible) // 5. If n == 0 (fewer than 5 eligible), return all zeros. Assign +1/n to the top n and -1/n to the bottom n. The top and bottom sets cannot overlap because n <= N/5. To guard against floating-point excess, if sum(|w|) > 2, multiply all weights by 2/sum(|w|). Return a weight for every ticker in the universe, with 0 for the rest. The history starts in 2015, so a full 52-week window is available well before 2018-01-01; no special handling of the first decision is needed beyond the eligibility checks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review same-weekday-seasonality-long-2020 --match yes` (or `--match no --note "..."`)
