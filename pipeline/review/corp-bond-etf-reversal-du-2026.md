# Corporate Bond ETF One-Month Reversal (shared-price-free) (`corp-bond-etf-reversal-du-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Shared Prices and Bond Reversal: Observation Time in Corporate Bond Predictability (Xuyan Du, 2026). https://doi.org/10.2139/ssrn.7813979
- Found by: ssrn (`doi:10.2139/ssrn.7813979`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a testable one-month reversal in corporate bonds. TRACE bond prices are not free, so I test it on corporate bond ETFs with a long-short design. The engine's next-session execution already separates the signal price from the trade price, which is the paper's point.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes from the provided history. Weights are +1/6 on the 3 lowest one-month returns and -1/6 on the 3 highest; break ties by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review corp-bond-etf-reversal-du-2026 --match yes` (or `--match no --note "..."`)
