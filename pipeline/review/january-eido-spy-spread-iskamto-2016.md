# Start-of-Week Effect in Indonesian Equities (`january-eido-spy-spread-iskamto-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Anomaly Pasar Pada Bursa Efek Indonesia (Dedi Iskamto, 2016). https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945
- Found by: openalex (`title:anomaly pasar pada bursa efek indonesia#start-of-week-effect-in-indonesian-equities`); text used: full text (https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945), read in memory
- One of several strategies in this paper: Start-of-week effect in Indonesian equities: The paper's second test compares returns at the start of the week with other days. Trade EIDO daily, holding it only over the first session of each week (our reading, as the paper does not define the window), in the direction of the anomaly or of its negative early-week estimate as fixed in advance.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests whether returns on the LQ45 index at the start of the week differ from other days, which can be traded on a daily-priced Indonesia ETF. The paper never says which days count as the start of the week and finds no significant effect, so this is a low-confidence test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Definisi Operasional, p. 392); our own choice: EIDO as the proxy for the LQ45 index.
- Rule 2: found in the paper (Metode Analisis Data, p. 392); our own choice: Defining the start of the week as the first session only; the paper does not say which days it covers.
- Rule 3: found in the paper (Hasil dan Pembahasan, Data Mingguan, p. 393); our own choice: Trading short in the window and holding cash otherwise; the paper gives only the return estimates.
- Rule 4: our own choice: The whole timing rule, which adapts the close-to-close window to the engine's next-close execution.

## Notes from extraction to coding
A weight returned on date d is filled at the close of the next session s1 and earns the return from s1 to the following session s2. Return {EIDO: -1.0} if s2 is in a later ISO week than s1 (s2 is the first session of its week), else {EIDO: 0.0}. Derive s1 and s2 from d with a deterministic NYSE holiday calendar, not from future price rows. Holidays: New Year's Day (Monday if it falls on Sunday, not observed if on Saturday), MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the usual Friday or Monday observance. Also include the special closures 2018-12-05 and 2025-01-09.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-eido-spy-spread-iskamto-2016 --match yes` (or `--match no --note "..."`)
