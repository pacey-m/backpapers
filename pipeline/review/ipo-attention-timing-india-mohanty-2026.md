# Pre-Listing Google Attention Share and Indian IPO Aftermarket Returns (`ipo-attention-timing-india-mohanty-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: The timing of investor attention and IPO performance in India: evidence from Google search data (Surya Kanta Mohanty, Jitendra Mahakud, 2026). https://doi.org/10.1080/23322039.2026.2772149
- Found by: openalex (`doi:10.1080/23322039.2026.2772149`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/23322039.2026.2772149?needAccess=true)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper describes a tradable signal: buy Indian IPOs whose Google search attention is concentrated before listing. That signal needs daily Google Search Volume Index data around each listing and Indian IPO stock prices, and neither is available from the engine's free daily price data.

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
      `python -m pipeline review ipo-attention-timing-india-mohanty-2026 --match yes` (or `--match no --note "..."`)
