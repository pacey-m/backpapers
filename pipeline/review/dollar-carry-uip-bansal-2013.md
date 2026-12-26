# G10 Carry Against the Dollar (Uncovered Interest Parity Violation) (`dollar-carry-uip-bansal-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Long-Run Risks Explanation of Predictability Puzzles in Bond and Currency Markets (Ravi Bansal, Ivan Shaliastovich, 2013). https://doi.org/10.1093/rfs/hhs108
- Found by: openalex (`doi:10.1093/rfs/hhs108#g10-carry-against-the-dollar-uip-violation`); text used: open-access PDF (https://red-files-public.s3.amazonaws.com/meetpapers/2012/paper_778.pdf), read in memory, references and proofs removed (5,743 characters)
- One of several strategies in this paper: G10 carry against the dollar (UIP violation): Following the paper's finding that higher-rate currencies do not depreciate as uncovered interest parity implies, at each month-end go long each G10 currency against USD if its interest rate is above the US rate and short it if below, with equal weights, using the G10 currency pairs.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's finding that higher-rate currencies fail to depreciate as uncovered interest parity implies translates directly into a dollar-based carry rule that daily G10 rates and interest differentials can test. It uses a different signal and market from a bond-premium strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The universe is the nine pairs. Use the engine's per-pair annual interest-rate difference on the decision date. Confirm its sign convention is base minus quote (the rate earned by a long position); if so, weight = sign(diff) / 9 for every pair, with no extra flip for USD_xxx pairs. NaN difference gives weight 0, and the other weights stay at 1/9. No price history or warm-up is needed beyond having a rate on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dollar-carry-uip-bansal-2013 --match yes` (or `--match no --note "..."`)
