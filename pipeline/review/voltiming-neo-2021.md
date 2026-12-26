# Volatility Timing with the Slope of Volatility Deciles (`voltiming-neo-2021`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Timing under Low-Volatility Strategy (Poh Ling Neo, Chyng Wen Tee, 2021). https://doi.org/10.3905/jpm.2021.1.293
- Found by: openalex (`doi:10.3905/jpm.2021.1.293`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (volatility-sorted deciles and the slope of their returns) needs only daily stock prices, so it can be tested on the point-in-time S&P 500. Only the abstract is available, so the test details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns without forward-filling across missing prices. Find month-end t-1 as the last session of the previous calendar month in the price index. If fewer than about 100 stocks are eligible, or the history before t-1 is shorter than 253 closes, return zero weights (or no position). Each decision is stateless: the signal depends only on the latest month. Split the ranked stocks with numpy.array_split, breaking ties by ticker so the result is deterministic. Members that are not in the chosen decile must get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review voltiming-neo-2021 --match yes` (or `--match no --note "..."`)
