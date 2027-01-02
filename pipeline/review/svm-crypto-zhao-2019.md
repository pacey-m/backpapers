# Hourly SVM Classifier Trading in Bitcoin, Ethereum and Litecoin (`svm-crypto-zhao-2019`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Cryptocurrency Price Prediction and Trading Strategies Using Support Vector Machines (David Zhao, Alessandro Rinaldo, Christopher Brookins, 2019). https://arxiv.org/abs/1911.11819
- Found by: arxiv (`arxiv:1911.11819`); text used: full text (https://arxiv.org/pdf/1911.11819), read in memory, references and proofs removed (2,371 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests its own hourly long-or-cash SVM strategy on BTC, ETH and LTC, but the classifier uses Blocktap on-chain metrics we do not have and a large feature set that is never fully listed. The signal therefore cannot be rebuilt.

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
      `python -m pipeline review svm-crypto-zhao-2019 --match yes` (or `--match no --note "..."`)
