# CNN Price-Chart Image Long-Short (Weekly) (`cnn-chart-images-jiang-2023`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: (Re‐)Imag(in)ing Price Trends (Jingwen Jiang, Bryan Kelly, Dacheng Xiu, 2023). https://doi.org/10.1111/jofi.13268
- Found by: openalex (`doi:10.1111/jofi.13268`); text used: full text (https://economics.yale.edu/sites/default/files/2023-11/The%20Journal%20of%20Finance%20-%202023%20-%20JIANG%20-%20Re%25E2%2580%2590%20Imag%20in%20ing%20Price%20Trends_0.pdf), read in memory, references and proofs removed (9,707 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sorts stocks on the output of a convolutional neural network trained on 1993-2000 chart images built from daily open, high, low, close and volume. We have neither that training data nor the means to build the model, and any close-only substitute would be a different signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 7.15, annual return: 0.83, annual vol: None
- Where: Table I, p. 3207, equal-weight panel, I5/R5 column, H-L row: weekly long-short decile spread, gross of trading costs, US stocks, test period 2001-2019. The value-weight version of the same strategy has a Sharpe ratio of 1.49 (p. 3208).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cnn-chart-images-jiang-2023 --match yes` (or `--match no --note "..."`)
