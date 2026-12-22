# Liquidity-Provision Reversal Switched Off in Crises (`crisis-gated-reversal-ls-kahraman-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Trader Leverage and Liquidity (Bige Kahraman, HEATHER E. TOOKES, 2017). https://doi.org/10.1111/jofi.12507
- Found by: openalex (`doi:10.1111/jofi.12507`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.12507)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It says margin traders' contrarian (reversal) trading supplies liquidity in normal times and that this reverses in crises. I implemented that as an S&P 500 short-term reversal long-short that stands aside when VIX is high.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision on the last session of the week. If fewer than 50 stocks have valid 5-day returns, hold flat. Decile size = floor(n/10), at least 1. ^VIX is used only for the signal, with weight 0. If VIX is missing on the decision date, use the last available value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crisis-gated-reversal-ls-kahraman-2017 --match yes` (or `--match no --note "..."`)
