# Leave-One-Out Foreign Signal Country ETF Long-Short (`foreign-signal-country-ls-wu-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: International Transmission of Investor Sentiment: Evidence from Stock Returns and Market Risk: International Transmission of Investor Sentiment: Evidence from Stock Returns and Market Risk (Dongli Wu, 2026). https://so01.tci-thaijo.org/index.php/bahcuojs/article/view/286113
- Found by: openalex (`title:international transmission of investor sentiment evidence from stock returns and market risk international transmission of investor sentiment evidence from stock returns and market risk`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's Sentix sentiment data is not free, but its tradable claim (foreign sentiment predicts domestic returns next week) can be approximated with a price-based leave-one-out foreign-return signal on country ETFs. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly return = close at the week's last session divided by close at the previous week's last session, minus 1. Hold flat on the first decision if there is fewer than one prior week of history. Ties are broken by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review foreign-signal-country-ls-wu-2026 --match yes` (or `--match no --note "..."`)
