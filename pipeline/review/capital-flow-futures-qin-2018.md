# Chinese Commodity Futures Trend Rule on Price, Volume and Open Interest (`capital-flow-futures-qin-2018`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Futures Quantitative Trading Strategies Based on Market Capital Flows (Qiaoxu Qin, GengJian Zhou, WeiZhou Lin, 2018). https://doi.org/10.11114/aef.v5i2.3008
- Found by: openalex (`doi:10.11114/aef.v5i2.3008`); text used: full text (https://redfame.com/journal/index.php/aef/article/download/3008/3230), read in memory, references and proofs removed (3,777 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and back-tests a trading rule on Chinese commodity futures, but the rule needs each contract's open interest, which the engine does not provide. Most of the named markets and the Chinese exchanges' prices are also out of reach.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.5485, annual return: 0.6107, annual vol: None
- Where: Section 5, Tables 5 and 6 (p. 182): back-test of the strategy on Chinese commodity futures, 2014-2015. The annual return is the geometric annualised figure (arithmetic: 78.42%). The table layout is garbled in the extracted text, and costs are not described.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review capital-flow-futures-qin-2018 --match yes` (or `--match no --note "..."`)
