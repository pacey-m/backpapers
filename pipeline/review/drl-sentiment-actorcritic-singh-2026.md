# Sentiment-Infused Actor-Critic DRL Stock Trading (`drl-sentiment-actorcritic-singh-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Financial Context-Rich Strategy for Actor-Critic based Agents: A Deep Reinforcement Learning Approach for Stock Trading (Hrishikesh Singh, Aarti Sharma, Millie Pant, 2026). https://arxiv.org/abs/2610.32237
- Found by: arxiv (`arxiv:2610.32237`); text used: arXiv HTML (https://arxiv.org/html/2610.32237)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy is a set of deep reinforcement learning agents (A2C, PPO, DDPG, TD3, SAC) trained on FinBERT sentiment scores from scraped news headlines for five Indian stocks. The core signal needs text/news data and trained models that free daily prices cannot supply.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.75, annual return: 0.7, annual vol: 0.2
- Where: Table 4, DDPG with deep sentiment infusion (best agent), one-year test June 2023 to June 2024. Other agents and variants range from about 1.2 to 2.5 Sharpe in Tables 2-4.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review drl-sentiment-actorcritic-singh-2026 --match yes` (or `--match no --note "..."`)
