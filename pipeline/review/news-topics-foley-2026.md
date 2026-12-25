# News Narrative Exposures and the Cross-Section of Stock Returns (`news-topics-foley-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Reading the News Without Hindsight: NoLBERT Topics and the Cross-Section of Stock Returns (Kevin Foley, Jonathan Hartadi, Shivesh Prakash, Charishma Takkallapalli, Swapnil Vatsal, 2026). https://arxiv.org/abs/2610.22745
- Found by: arxiv (`arxiv:2610.22745`); text used: arXiv HTML (https://arxiv.org/html/2610.22745), references and proofs removed (2,310 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy ranks stocks mainly on their exposure to news-topic attention shocks, built from about 1.26 million articles with language models, and no free daily price series can stand in for that text. Its price-only benchmark uses no text and is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.12, annual return: None, annual vol: None
- Where: Table 3 (monthly, test period 2022-2024): equal-weight combination of all readers and models, price + text features with 63-day shocks, decile long-short, net of 10 bp trading costs. The buffered version in the same row has Sharpe 1.19, return 12.4% and volatility 10.4%.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review news-topics-foley-2026 --match yes` (or `--match no --note "..."`)
