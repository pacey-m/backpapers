# Extreme-Return Stocks (Institutional Selling Heuristic Proxy), SPY-Hedged (`extreme-return-sold-proxy-akepanidtaworn-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Selling Fast and Buying Slow: Heuristics and Trading Performance of Institutional Investors (Klakow Akepanidtaworn, Rick Di Mascio, Alex Imas, Lawrence Schmidt, 2023). https://doi.org/10.1111/jofi.13271
- Found by: openalex (`doi:10.1111/jofi.13271`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.13271)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It implies that stocks institutions sell on salient extreme past returns tend to outperform afterwards, which can be proxied with price-based extreme-return stocks hedged by SPY. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights: long book sums to +1.0 and is split equally across the top-decile and bottom-decile names. SPY is -1.0. If fewer than 50 stocks have valid 63-day history, hold cash. SPY must not be included in the ranking.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review extreme-return-sold-proxy-akepanidtaworn-2023 --match yes` (or `--match no --note "..."`)
