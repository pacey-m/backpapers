# SME IPO Grey Market Premium and Post-Listing Reversion (NSE Emerge) (`sme-ipo-gmp-reversion-kaur-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Pre - and Post - Listing Performance of the SME IPOS on the NSE Emerge Platform: A Comparative Study (Guneet Kaur, Rupali Dilip Taru, 2026). https://doi.org/10.62823/jmme/16.04.9726
- Found by: openalex (`doi:10.62823/jmme/16.04.9726`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is the pre-listing grey market premium of Indian SME IPOs on NSE Emerge, with returns measured from listing day to 12 months afterwards. No free Yahoo daily price series carries GMP data or these micro-cap IPO prices, and no ETF or index proxy fits.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sme-ipo-gmp-reversion-kaur-2026 --match yes` (or `--match no --note "..."`)
