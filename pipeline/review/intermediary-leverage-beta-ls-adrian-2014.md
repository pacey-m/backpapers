# Broker-Dealer Factor Beta Long-Short (price proxy for intermediary leverage) (`intermediary-leverage-beta-ls-adrian-2014`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Financial Intermediaries and the Cross‐Section of Asset Returns (Tobias Adrian, Erkko M. Etula, Tyler Muir, 2014). https://doi.org/10.1111/jofi.12189
- Found by: openalex (`doi:10.1111/jofi.12189`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's exact factor (shocks to broker-dealer leverage from quarterly Flow of Funds data) is not available. A price-based proxy, ranking S&P 500 stocks on their exposure to the broker-dealer sector's return after removing the market, gives a testable long-short rule, but it is a loose approximation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
IAI has traded since 2006, so there is enough history. Drop stocks with missing returns in the window. Use a plain OLS via numpy lstsq. Weights are zero on IAI and SPY. If fewer than 50 stocks have valid signals, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intermediary-leverage-beta-ls-adrian-2014 --match yes` (or `--match no --note "..."`)
