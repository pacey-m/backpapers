# Pattern-Conditioned Markov Probability of Upward Movement (SPY, daily) (`pattern-markov-updown-spy-singh-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: State-Reward Alignment and Rich State Representations in Financial Reinforcement Learning (Yash Singh, 2026). https://doi.org/10.2139/ssrn.7707598
- Found by: ssrn (`doi:10.2139/ssrn.7707598`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's RL system cannot be rebuilt, because the engine cannot train models and the data is minute-level with 89 features. Its best-documented signal, a Markov-transition probability of an up move conditioned on a pattern, can be approximated on daily closes, so this is a loose, low-confidence proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use at most the last 500 daily returns. For the current day t, the pattern is the signs of returns t-2..t. Candidate matches are days s < t with the same 3-sign pattern ending at s, where the return at s+1 is known (s+1 <= t). Return 'flat' if fewer than 504 closes are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pattern-markov-updown-spy-singh-2026 --match yes` (or `--match no --note "..."`)
