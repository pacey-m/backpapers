# Globalization Risk Premium: Low-Shipping-Cost Minus High-Shipping-Cost Industries (`globalization-premium-lowship-barrot-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Globalization Risk Premium (Jean-Noël Barrot, Erik Loualiche, Julien Sauvagnat, 2019). https://doi.org/10.1111/jofi.12780
- Found by: openalex (`doi:10.1111/jofi.12780`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.12780)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core signal is an industry's shipping cost, which comes from trade data and not from prices. Because the sort is a stable industry characteristic, a fixed long-short between low-shipping-cost and high-shipping-cost industry ETFs can approximate it. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights; recompute each month-end. Ignore the first decision if any ticker lacks data. Weights: SMH, IHI, IBB = +0.1667 each; XLB, XME = -0.25 each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review globalization-premium-lowship-barrot-2019 --match yes` (or `--match no --note "..."`)
