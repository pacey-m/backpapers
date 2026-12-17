# Short Bitcoin During the FIFA World Cup (`worldcup-btc-short-wendy-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Examining the return dynamics of Bitcoin and Ethereum around major international football tournaments (Wendy Wendy, Hansen Tandra, Mochammad Ridwan Ristyawan, 2026). https://doi.org/10.21511/imfi.23(4).2026.16
- Found by: openalex (`doi:10.21511/imfi.23(4).2026.16`); text used: abstract only (open-access PDF: GET https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/25563/IMFI_2026_04_Wendy.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a calendar effect (negative Bitcoin returns during FIFA World Cup periods) that can be traded with a short BTC-USD position in fixed date windows. Details are filled in from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Dates are hardcoded and the strategy needs no price history. Return weight -1 for BTC-USD when the next session date lies in a window and 0 otherwise. Windows already past the data end are simply never reached.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review worldcup-btc-short-wendy-2026 --match yes` (or `--match no --note "..."`)
