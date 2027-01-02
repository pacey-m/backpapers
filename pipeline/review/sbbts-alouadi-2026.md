# Daily Stock Direction Forecasts Trained on Synthetic Schrödinger-Bass Paths (`sbbts-alouadi-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: SBBTS: A Unified Schrödinger-Bass Framework for Synthetic Financial Time Series (Alexandre Alouadi, Grégoire Loeper, Célian Marsala, Othmane Mazhar, Huyên Pham, 2026). https://arxiv.org/abs/2604.07159
- Found by: arxiv (`arxiv:2604.07159`); text used: full text (https://arxiv.org/html/2604.07159), read in memory, references and proofs removed (3,590 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper trades S&P 500 stocks daily on up/down probabilities from TabICL, a pretrained transformer further trained on paths from a neural generator (SBBTS). Neither model can be rebuilt with numpy, pandas and math, and the paper tests no simpler trading rule of its own.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.113, annual return: None, annual vol: None
- Where: Table 1, SBBTS column (test set July 2020 to December 2021, mean of 5 seeds, no transaction costs). The same column's average daily return (0.143%) and daily standard deviation (0.108%) appear inconsistent with this Sharpe ratio, so the table's units should be checked.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sbbts-alouadi-2026 --match yes` (or `--match no --note "..."`)
