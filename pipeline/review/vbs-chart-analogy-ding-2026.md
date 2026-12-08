# Visual Belief Score: Chart-Analogy Long-Short on S&P 500 Stocks (`vbs-chart-analogy-ding-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Human-Like and Machine Learning from Stock Charts: Complementary or Redundant? (Jing Ding, Tao Shen, Lin Tan, 2026). https://doi.org/10.2139/ssrn.7730201
- Found by: ssrn (`doi:10.2139/ssrn.7730201`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The analogy-based visual belief score (VBS) scores a stock by the later returns of past charts that look like its current chart. A nearest-neighbour search over normalised 20-day price paths of S&P 500 stocks approximates it using prices only. The paper's learned representations, its volume input and its direct machine-learning signal cannot be reproduced, so this is a low-confidence, abstract-only proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the whole available history window (up to about 500 sessions) for library end dates, stepping back by 5 sessions from t-5. Build the library only from columns present in the current members' price frame and skip any vector with NaNs. Compute distances with numpy in chunks (for example 100 queries at a time against roughly 50k library vectors) to limit memory, and use np.argpartition for the 50 nearest. Implement the same-stock exclusion by masking library rows whose stock equals the query stock and whose end session is at or after t-20 before selecting neighbours. If the library has fewer than 50 valid vectors, return no positions. Use log returns for the forward outcomes. Break ranking ties by ticker order so the result is deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vbs-chart-analogy-ding-2026 --match yes` (or `--match no --note "..."`)
