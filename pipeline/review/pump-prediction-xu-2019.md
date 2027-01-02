# Buying Predicted Pump-and-Dump Target Coins (`pump-prediction-xu-2019`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The Anatomy of a Cryptocurrency Pump-and-Dump Scheme (Jiahua Xu, Benjamin Livshits, 2019). https://arxiv.org/abs/1811.10109
- Found by: arxiv (`arxiv:1811.10109`); text used: full text (https://arxiv.org/html/1811.10109), read in memory, references and proofs removed (4,264 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests its own strategy (buy the coins a random forest flags as likely pump targets), but the signal needs labelled Telegram pump events and coin data from the Cryptopia exchange, which we do not have.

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
      `python -m pipeline review pump-prediction-xu-2019 --match yes` (or `--match no --note "..."`)
