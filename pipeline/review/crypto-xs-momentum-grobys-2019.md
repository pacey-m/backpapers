# Cryptocurrency 12-1-1 Momentum (Winner minus Loser Quintiles) (`crypto-xs-momentum-grobys-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cryptocurrencies and momentum (Klaus Grobys, Niranjan Sapkota, 2019). https://doi.org/10.1016/j.econlet.2019.03.028
- Found by: openalex (`doi:10.1016/j.econlet.2019.03.028`); text used: full text (https://osuva.uwasa.fi/server/api/core/bitstreams/ffee5cb1-92a8-443e-a117-cbaacd8a1028/content), read in memory, references and proofs removed (2,073 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly winner-minus-loser momentum portfolio on cryptocurrencies, and its signal needs only daily crypto closes. The main version is the 12-1-1 quintile sort, the first one it defines in full, not the weekly 4-week tercile rule in the abstract-based entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Methodology); our own choice: The specific 16 coins, limited by data availability
- Rule 2: found in the paper (Section 2, Methodology); our own choice: Decision on the last day of the month with execution at the next close
- Rule 3: found in the paper (Section 2, Methodology); our own choice: Requiring a current price on the decision date
- Rule 4: found in the paper (Section 2, Methodology)
- Rule 5: found in the paper (Section 2, Methodology); our own choice: Rounding of the group size and the minimum of 5 coins
- Rule 6: found in the paper (Section 2, Methodology)
- Rule 7: found in the paper (Section 2, Methodology)

## Notes from extraction to coding
Build month-end closes from the daily data (last UTC day of each calendar month). With m the current month-end, signal = P[m-1] / P[m-12] - 1. This needs about 400 calendar days of history. Do not forward-fill a coin across long gaps: if a month-end price is missing (no observation within a few days before it), the coin is ineligible. A coin whose series has stopped is ineligible. Break ties by ticker order so the result is deterministic. Gross exposure is 2 (1 long, 1 short). The short leg can lose very heavily when a small coin jumps; this is part of the authors' portfolio, so add no cap. If a listed ticker turns out to have no usable Yahoo data, drop it and record that in the deviations.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-xs-momentum-grobys-2019 --match yes` (or `--match no --note "..."`)
