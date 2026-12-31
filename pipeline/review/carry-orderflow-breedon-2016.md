# Dollar Carry Trade in Euro and Yen (`carry-orderflow-breedon-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Carry Trades, Order Flow, and the Forward Bias Puzzle (Francis Breedon, Dagfinn Rime, Paolo Vitale, 2016). https://doi.org/10.1111/jmcb.12328
- Found by: openalex (`doi:10.1111/jmcb.12328`); text used: full text (https://web.archive.org/web/2id_/https://biopen.bi.no/bi-xmlui/bitstream/11250/2405230/1/Rime%20JMCB%202016.pdf), read in memory, references and proofs removed (8,212 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's trade is the carry trade (hold the higher-rate currency against the lower-rate one) in the dollar pairs it studies, and daily currency prices and interest rates are enough to test it. The order-flow data it uses to explain the profits is not needed to take the position.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, discussion of Table 4)
- Rule 2: found in the paper (Section 2, literature review); our own choice: Holding nothing when the two rates are exactly equal.
- Rule 3: found in the paper (Section 3.2, footnote 10); our own choice: Deciding on the last session of the month.
- Rule 4: our own choice: Equal notional of 50% of NAV per pair, with no scaling, stops or filters.

## Notes from extraction to coding
Use the engine's per-pair annual interest-rate difference. Check its sign convention so that a long position always sits in the higher-yielding currency (positive base-minus-quote means weight +0.5, negative means -0.5). If the difference is missing for a pair, give that pair weight 0; do not reallocate its share to the other pair. No price history or warm-up is needed. The positions may stay unchanged for long stretches, which is expected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-orderflow-breedon-2016 --match yes` (or `--match no --note "..."`)
