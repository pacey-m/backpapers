# Green F-Score Sorting of Polish Banks (`green-fscore-banks-poland-muszynski-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Green Value Investing in the Banking Sector: The Effectiveness of a Green F-Score Strategy in Poland as a CEE Case Study (Mateusz Muszyński, Krzysztof Podgórski, 2026). https://doi.org/10.3390/su182211732
- Found by: openalex (`doi:10.3390/su182211732`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy sorts Polish banks on a Green F-Score built from financial-statement ratios and EU Taxonomy Green Asset Ratio disclosures. Free daily prices cannot supply either input, even approximately.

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
      `python -m pipeline review green-fscore-banks-poland-muszynski-2026 --match yes` (or `--match no --note "..."`)
