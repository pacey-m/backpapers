# Turn-of-the-Month Switching in International Country ETFs (`tom-international-etfs-chen-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Return-enhancing strategies with international ETFs: Exploiting the turn-of-the-month effect (Haiwei Chen, Sang Heon Shin, Xu Sun, 2015). https://doi.org/10.61190/fsr.v31i3.3338
- Found by: openalex (`doi:10.61190/fsr.v31i3.3338`); text used: full text (https://openjournals.libs.uga.edu/fsr/article/download/3338/2971), read in memory, references and proofs removed (2,792 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a clear calendar rule: hold an international country ETF over the turn-of-the-month window and T-bills otherwise. It needs only daily closes of the paper's own nine iShares ETFs and a T-bill ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data); our own choice: Equal 1/9 weighting of the nine country strategies in one portfolio
- Rule 2: found in the paper (Table 3 caption)
- Rule 3: found in the paper (Section 4.3, definition of Strategy 3); our own choice: Order timing one session ahead of the fill
- Rule 4: found in the paper (Section 5, Summary and conclusion); our own choice: BIL as the T-bill holding
- Rule 5: our own choice: Use of the scheduled NYSE calendar and trading only when the state switches

## Notes from extraction to coding
Build the NYSE calendar deterministically with pandas; never infer month-end from future price rows. Scheduled holidays: New Year's Day (Sunday moves to Monday; a Saturday New Year's Day gives no holiday, so 31 December is a session), Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas (the last three fixed-date ones with the usual Saturday-to-Friday and Sunday-to-Monday observance where applicable). Also include the special closures announced in advance: 2018-12-05 and 2025-01-09.

For decision date t, s is the first session after t. Let k be the 1-based ordinal of s among the sessions of its month, and r the number of sessions in that month after s. Hold the ETFs if r <= 1 or k <= 2, otherwise BIL. So the switch into the ETFs is decided on the third-to-last session, and the switch back to BIL is decided on the second session of the month.

Return 'no change' when the target state equals the one already held. On the first decision, set the target for the current state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-international-etfs-chen-2015 --match yes` (or `--match no --note "..."`)
