# Uncertainty-Aware Adaptive Safety Shield for DRL Trade Execution (`uaas-execution-shield-wei-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Uncertainty-Aware Adaptive Safety Shielding for Deep Reinforcement Learning-Based Optimal Trade Execution (Katherine Wei, Rachel Wallace, 2026). https://doi.org/10.66238/alg.intell.v2i3.72
- Found by: openalex (`doi:10.66238/alg.intell.v2i3.72`); text used: open-access PDF (https://www.algointel.org/index.php/algointel/article/download/72/100), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper describes a reinforcement-learning shield for optimal trade execution, tested only in a simulator. It is a way of executing a parent order cheaply, with no tradable signal on daily prices. Its inputs (order-book-style features, volume and a simulated regime process) are not available as free daily prices.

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
      `python -m pipeline review uaas-execution-shield-wei-2026 --match yes` (or `--match no --note "..."`)
