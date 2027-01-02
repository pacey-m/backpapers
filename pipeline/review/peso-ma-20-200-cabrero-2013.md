# Mexican Peso Futures 20/200-Day Moving-Average Crossover (`peso-ma-20-200-cabrero-2013`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Eficiencia en el Mercado Accionario: Nueva Evidencia para el Caso Mexicano (Fausto Hernández Trillo, Rodolfo Cermeño, Rodrigo Cabrero, Banorte, 2013). https://doi.org/10.21919/remef.v8i1.41
- Found by: openalex (`doi:10.21919/remef.v8i1.41#peso-futures-20-200-day-moving-average-crossover`); text used: full text (https://www.remef.org.mx/index.php/remef/article/download/41/67), read in memory
- One of several strategies in this paper: Peso futures 20/200-day moving-average crossover: Daily rule on Mexican peso futures: go long when the 20-day moving average crosses above the 200-day average and short when it crosses below, staying out until the first buy signal. It is a much slower trend signal than the 0.5% filter.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a 20/200-day moving-average rule on Mexican peso futures, which can be built directly with 6M=F. It holds positions over months, far longer than the 0.5% filter entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.3, p. 59); our own choice: Using the CME quote in dollars per peso as the signal series
- Rule 2: found in the paper (Section 2.3, p. 61); our own choice: Simple (equal-weighted) moving averages
- Rule 3: found in the paper (Section 2.3, p. 61)
- Rule 4: found in the paper (Section 2.3, p. 61)
- Rule 5: found in the paper (Section 2.3, p. 61); our own choice: An average already above at the first defined date is not treated as a buy signal
- Rule 6: found in the paper (Section 2.3, p. 59); our own choice: Notional exposure of 100% of NAV

## Notes from extraction to coding
Rebuild the state from the whole available 6M=F history on every call, so it is deterministic: walk the sessions in order where both averages are defined at t and t-1 (at least 201 closes), and apply the buy and sell crossings in sequence. The state starts at 0. Only a buy crossing moves it from 0 to +1. A sell crossing moves +1 to -1 and leaves 0 unchanged. A buy crossing moves -1 to +1. Return the current state as the weight of 6M=F. Drop missing closes before computing the rolling means.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review peso-ma-20-200-cabrero-2013 --match yes` (or `--match no --note "..."`)
