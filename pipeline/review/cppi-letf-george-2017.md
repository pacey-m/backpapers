# Portfolio Insurance with a 2x Leveraged S&P 500 ETF (CPPI) (`cppi-letf-george-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Portfolio insurance using leveraged ETFs (Jeffrey George, William J. Trainor, 2023). https://doi.org/10.61190/fsr.v26i4.3373
- Found by: openalex (`doi:10.61190/fsr.v26i4.3373`); text used: full text (https://openjournals.libs.uga.edu/fsr/article/download/3373/3000), read in memory, references and proofs removed (4,872 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and test a complete CPPI rule on S&P 500 leveraged ETFs, including a test with the real fund SSO, and it needs only daily prices. I describe the 2x version, the first leveraged one they define, with short Treasuries as the safe asset.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.53, annual return: 0.106, annual vol: 0.1223
- Where: Table 3, column CPPI 2x: annual returns 1947-2016 with simulated 2x LETF returns, one-year T-bill as safe asset, 2.5% rebalancing trigger and 90% annual floor. The return is the arithmetic average of annual returns.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methodology); our own choice: SHV as the stand-in for the one-year Treasury; next-close execution
- Rule 2: found in the paper (Section 3, after Table 2); our own choice: Resetting the SPY reference price at the annual reset
- Rule 3: found in the paper (Section 3, CPPI formula); our own choice: Tracking VP with a cost-free model portfolio
- Rule 4: found in the paper (Section 3, rebalancing example)
- Rule 5: found in the paper (Section 3, Methodology); our own choice: The stated expectation of how often SSO is at zero
- Rule 6: found in the paper (Section 3, Methodology); our own choice: Entry at the model portfolio's current weights on the first decision

## Notes from extraction to coding
Rebuild the model portfolio on every call from price history only. Start at the last row of the previous calendar year (VP = 1, F = 0.9, SSO 0.25, SHV 0.75, reference = SPY close) and step forward day by day: drift both holdings with their close-to-close returns, then check the trigger and rebalance the model if it fires. Today is the reset day if it is the last weekday of December, i.e. the next weekday falls in the next year. The engine calendar then needs no lookahead, and the reset takes priority over a trigger on the same day. Return target weights only on a reset day, on a day when the model rebalances today, or when no position is held (use the model's drifted weights in that case). Otherwise return 'no change'. Use >= 0.025 on the absolute SPY change. SPY weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cppi-letf-george-2017 --match yes` (or `--match no --note "..."`)
