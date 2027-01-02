# Wikipedia Page-View Attention Reversal in Cryptocurrencies (`wikipedia-attention-elbahrawy-2019`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Wikipedia and Digital Currencies: Interplay Between Collective Attention and Market Performance (Abeer ElBahrawy, Laura Alessandretti, Andrea Baronchelli, 2019). https://arxiv.org/abs/1902.04517
- Found by: arxiv (`arxiv:1902.04517#wikipedia-page-view-attention-strategy`); text used: full text (https://arxiv.org/html/1902.04517), read in memory, references and proofs removed (10,035 characters)
- One of several strategies in this paper: Wikipedia page-view attention strategy: The paper's main strategy: each day, short a cryptocurrency if views of its Wikipedia page rose from the previous day and buy it otherwise, entering the next day and holding one day, on the margin-traded coins. It needs daily Wikipedia page-view data.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests this strategy, but its only signal is the daily change in each coin's Wikipedia page views, and our data has no page views. A price or volume stand-in would be a different strategy.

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
      `python -m pipeline review wikipedia-attention-elbahrawy-2019 --match yes` (or `--match no --note "..."`)
