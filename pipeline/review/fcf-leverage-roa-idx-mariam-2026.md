# Free Cash Flow and Leverage Tilt in IDX Consumer Non-Cyclicals (`fcf-leverage-roa-idx-mariam-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Free Cash Flow and Leverage on Financial Performance of Consumer Non-Cyclicals Firms, 2021–2025 (Siti Mariam, Nenda Marliani, 2026). https://doi.org/10.61401/relevansi.v10i6.797
- Found by: openalex (`doi:10.61401/relevansi.v10i6.797`); text used: open-access PDF (https://jurnal.stiekrakatau.ac.id/index.php/relevansi/article/download/797/560), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an accounting panel regression of ROA on free cash flow and leverage for Indonesian consumer non-cyclical firms. It describes no trading strategy, and its signals need firm financial statements that daily price data cannot provide. It is a regression study rather than a strategy, but a leverage/free-cash-flow tilt is the closest tradable reading, so it is listed for reference as not replicable.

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
      `python -m pipeline review fcf-leverage-roa-idx-mariam-2026 --match yes` (or `--match no --note "..."`)
