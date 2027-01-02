# VIX-Filtered Overnight Drift in Micro-Cap Stocks (`vix-percentile-overnight-faria-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Night Shift: Overnight Drift Anomaly in Small-Cap ETFs (Fernando Arruda de Faria, 2026). https://doi.org/10.5281/zenodo.20085878
- Found by: openalex (`doi:10.5281/zenodo.20085878#vix-rolling-percentile-overnight-filter-headline-strategy`); text used: full text (https://zenodo.org/records/20085879/files/night_shift_2026.pdf), read in memory, references and proofs removed (4,405 characters)
- One of several strategies in this paper: VIX rolling-percentile overnight filter (headline strategy): Buy IWC at the close and sell at the next open only when the VIX close is in the lower half of its trailing 252-day distribution, sized linearly from 1.2x at the trailing minimum to 0.4x at the median cutoff, otherwise cash. Decided daily; it needs the VIX index together with overnight execution.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy holds IWC only from the close to the next open and sizes it from the VIX index. The engine can trade the open only in intraday mode, which cannot read index tickers such as ^VIX, and daily mode would hold through the trading day or use a different holding window.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.64, annual return: 0.1093, annual vol: None
- Where: Section VIII.C, production specification (IWC, VIX rolling-percentile filter with 1.2x to 0.4x sizing, 2 bps per leg), 2014-2025 test window at 1x leverage. The paper is inconsistent: Table 4 gives 2.01 for IWC with the unscaled 50% filter, and Table 3's 1.64 refers to that unscaled filter on IWO.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-percentile-overnight-faria-2026 --match yes` (or `--match no --note "..."`)
