# Hedge Fund Letter Consensus on Monetary Policy (`hf-policy-expectations-coggi-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Monetary Policy Expectations of Sophisticated Investors (Patrick Coggi, Francesco A. Franzoni, Pietro Lazzaretto, Michael Weber, 2026). https://doi.org/10.2139/ssrn.7673758
- Found by: ssrn (`doi:10.2139/ssrn.7673758`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is built by a fine-tuned language model from a corpus of hedge fund investor letters, which no free daily price series can stand in for. A price-based proxy would test a different idea, since the paper's claim is that the letters add information beyond market-implied rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hf-policy-expectations-coggi-2026 --match yes` (or `--match no --note "..."`)
