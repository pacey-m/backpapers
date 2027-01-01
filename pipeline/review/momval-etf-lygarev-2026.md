# Equal-Weight US Momentum and Value Factor ETF Combination (`momval-etf-lygarev-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: СРАВНИТЕЛЬНЫЙ АНАЛИЗ ФАКТОРНЫХ ИНВЕСТИЦИОННЫХ СТРАТЕГИЙ НА ГЛОБАЛЬНЫХ РЫНКАХ: MOMENTUM, VALUE, QUALITY И LOW VOLATILITY (Лыгарев Максим Сергеевич, ЯРОСЛАВ СЕРГЕЕВИЧ ЛЫГАРЕВ, МАРГАРИТА ВИТАЛЬЕВНА КАРЕВА, 2026). https://doi.org/10.26726/rppe2026v12caofi
- Found by: openalex (`doi:10.26726/rppe2026v12caofi`); text used: full text (https://www.rppe.ru/index.php/rppe/article/download/3570/3367), read in memory, references and proofs removed (1,555 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's only constructed portfolio is a 50/50 mix of a momentum ETF and a value ETF, which daily ETF prices can test directly. It is a static long-only allocation with no trading signal, and the authors themselves find it does not beat its stronger component.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.595, annual return: None, annual vol: None
- Where: Table 9, p. 319: US 50/50 MTUM+VLUE portfolio, Sharpe at 10 bp transaction costs (0.596 at zero costs; Table 8 shows 0.60). Monthly excess returns over 13-week T-bills, July 2015 to December 2025.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 8 (US row), p. 318)
- Rule 2: found in the paper (Results, transaction cost stress test, p. 318); our own choice: Rebalancing on the last session of each month

## Notes from extraction to coding
Return {MTUM: 0.5, VLUE: 0.5} on every monthly decision date, including the first. No lookback or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momval-etf-lygarev-2026 --match yes` (or `--match no --note "..."`)
