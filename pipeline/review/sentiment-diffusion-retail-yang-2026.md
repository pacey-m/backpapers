# Social Media Sentiment Diffusion and Retail Irrational Trading (`sentiment-diffusion-retail-yang-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Computational Analysis of Social Media Sentiment Diffusion and Its Effects on Irrational Trading Decisions among Retail Investors (Yuetong Yang, 2026). https://doi.org/10.54254/2753-8818/2026.39645
- Found by: openalex (`doi:10.54254/2753-8818/2026.39645`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a behavioural experiment and text-mining study (StockTwits posts classified with FinBERT, Hawkes diffusion, and a 240-participant experiment) that measures effects on portfolio allocation. It gives no trading rule, and its core signals need social media text data that no free daily price series can supply.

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
      `python -m pipeline review sentiment-diffusion-retail-yang-2026 --match yes` (or `--match no --note "..."`)
