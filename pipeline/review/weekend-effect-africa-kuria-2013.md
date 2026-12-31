# Monday-to-Thursday Day-of-the-Week Trade on African Equities (`weekend-effect-africa-kuria-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Stock Market Anomalies: A Study of Seasonal Effects on Average Returns of Nairobi Securities Exchange (Allan Muchemi Kuria, George Kamau Riro, 2013). https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf
- Found by: openalex (`title:stock market anomalies a study of seasonal effects on average returns of nairobi securities exchange`); text used: full text (https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf), read in memory, references and proofs removed (5,939 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The full paper proposes a concrete day-of-the-week trade, buying on Monday and selling on Thursday, which needs only daily closes. The Nairobi indices are not in our data, so it is tested on an Africa equity ETF as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2 Sources of Data, p. 210); our own choice: AFK as proxy; 100% position size; next-close execution
- Rule 2: found in the paper (Section 5.0 Discussions, p. 214); our own choice: Friday decision date so that the order fills at Monday's close
- Rule 3: found in the paper (Section 5.0 Discussions, p. 214)
- Rule 4: found in the paper (Section 5.0 Discussions, p. 214); our own choice: cash between the sale and the next purchase

## Notes from extraction to coding
Use the weekday of the latest date in the history: Friday, Monday or Tuesday gives {AFK: 1.0}; Wednesday or Thursday gives {AFK: 0.0}. The target applies from the next session's close, so these weekdays are already shifted by one session: do not shift them again. No holiday calendar or look-ahead is needed. Before the first Friday, Monday or Tuesday decision the portfolio is in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekend-effect-africa-kuria-2013 --match yes` (or `--match no --note "..."`)
