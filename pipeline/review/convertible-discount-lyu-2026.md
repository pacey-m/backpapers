# Index-Hedged Convertible Bond Discount Trade (`convertible-discount-lyu-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The Impact of Institutional Constraints on Arbitrage Behavior: A Case Study of Guangda Convertible Bond (Qinzhou Lyu, 2026). https://doi.org/10.56028/aemr.18.1.116-122.2026
- Found by: openalex (`doi:10.56028/aemr.18.1.116-122.2026`); text used: open-access PDF (https://madison-academic.com/index.php/aemr/article/download/97/97), read in memory, references and proofs removed (1,936 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's tradable idea is to buy a convertible that is deeply cheap against its fair value and partly hedge the equity risk with an index instrument. This can be loosely tested on a US convertible bond ETF, although the original single Chinese bond and its option-model valuation cannot be reproduced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
At least 312 daily returns (313 closes) are needed; before that, hold nothing. The position state is whether CWB currently has a non-zero weight. On the entry day use the current h regardless of the weekday. After an exit, a new entry is allowed from the next session. The last session of the week should be determined from the NYSE calendar as the engine provides it, without looking at future prices. Gross exposure is at most 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review convertible-discount-lyu-2026 --match yes` (or `--match no --note "..."`)
