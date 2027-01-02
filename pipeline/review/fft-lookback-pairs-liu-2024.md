# Copper and Ferrosilicon Pairs Trade with a Fourier-Based Lookback Window (`fft-lookback-pairs-liu-2024`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Empirical Analysis of Lookback Window Optimization in Pairs Trading Using Fast Fourier Transform (Kefei Liu, 2024). https://doi.org/10.54254/2754-1169/2024.19293
- Found by: openalex (`doi:10.54254/2754-1169/2024.19293`); text used: full text (https://aemps.ewaoa.com/article/view/19293.pdf), read in memory, references and proofs removed (1,838 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a pairs trade between Shanghai copper futures and Zhengzhou ferrosilicon futures, and neither Chinese market is in our data. No available instrument holds ferrosilicon, and moving the rule to other markets would make it a different strategy.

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
      `python -m pipeline review fft-lookback-pairs-liu-2024 --match yes` (or `--match no --note "..."`)
