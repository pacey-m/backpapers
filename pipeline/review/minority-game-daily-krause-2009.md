# Minority-Game Predictions with Adaptive Memory Length (Daily) (`minority-game-daily-krause-2009`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Evaluating the performance of adapting trading strategies with different memory lengths (Andreas Krause, 2009). https://arxiv.org/abs/0901.0447
- Found by: arxiv (`arxiv:0901.0447#daily-minority-game-prediction`); text used: full text (https://arxiv.org/pdf/0901.0447), read in memory, references and proofs removed (5,833 characters)
- One of several strategies in this paper: Daily minority-game prediction: The paper's headline version: the same adaptive rule selection (memory 1 to 10) on daily up/down moves of each S&P 500 member, holding a stock when the next day is predicted up and cash otherwise, in equal weights with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The one-day forecast must be traded at the close of the day it is made, but the point-in-time S&P 500 universe is daily only and fills at the next close, so it would earn the wrong day's return. One-minute data can only be used with a fixed list of stocks, which would introduce survivorship bias.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules require only 480 past price changes, calling this our choice, but the paper states a 500-day learning period. Require 500. Also, the deviations start strategy scoring with 2016 prices although prices from 2015 are available; accumulate scores from the earliest 2015 price. (the paper: "500 trading days in which the system learns the best predictions")

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review minority-game-daily-krause-2009 --match yes` (or `--match no --note "..."`)
