# CS:GO Skin Investing: Cheap-Item Tilt and Seasonality (`skin-returns-penny-effect-dobrynskaya-2025`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Videogame Attributes as Alternative Investments (Victoria V. Dobrynskaya, Vladimir Strelnikov, 2025). https://doi.org/10.1142/s201013922640001x
- Found by: openalex (`doi:10.1142/s201013922640001x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's returns come from monthly prices of 4,565 CS:GO skins on the Steam market. No Yahoo daily price series carries this, and the paper gives no tradable rule beyond describing these returns. The January/April seasonality and the penny-stock effect exist only in skin prices.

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
      `python -m pipeline review skin-returns-penny-effect-dobrynskaya-2025 --match yes` (or `--match no --note "..."`)
