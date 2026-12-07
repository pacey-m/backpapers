# Band-Pass Cycle Slope Overlay (Equal-Weight Signal, Cap-Weight Exposure) (`spectral-leadlag-overlay-shaw-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Spectral Lead–Lag and Cost-Aware Allocation in Egyptian Equity Benchmarks (Louise Shaw, Khalid Saqr, 2026). https://doi.org/10.66977/xsci.2611.0035
- Found by: openalex (`doi:10.66977/xsci.2611.0035`); text used: open-access PDF (https://xsci.com/preprint/doi/10.66977/xsci.2611.0035.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The rule needs only daily closes: a causal band-pass filter on an equal-weighted broad index's returns sets exposure (100% or 50%) to a cap-weighted large-cap index. Yahoo has no EGX100EWI series and no tradable EGX30, so we test the same structure with US ETF proxies (RSP as the signal, SPY as the traded asset), which makes this a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
scipy is not available, so implement butter(2, [2/55, 2/25], btype='band') by hand. (1) Use the analog 2nd-order Butterworth lowpass prototype with poles at exp(i*pi*(2k+1+N)/(2N)) for k = 0, 1 and N = 2. (2) Prewarp with fs_internal = 2: warped = 4*tan(pi*Wn/2), so w1 = 4*tan(pi*(2/55)/2) and w2 = 4*tan(pi*(2/25)/2), bw = w2 - w1 and w0 = sqrt(w1*w2). (3) Do the lowpass-to-bandpass transform: each pole p maps to the two roots of s^2 - p*bw*s + w0^2 = 0, i.e. p*bw/2 ± sqrt((p*bw/2)^2 - w0^2). This adds N zeros at s = 0 and keeps gain k = bw^N. (4) Apply the bilinear transform with fs = 2: z = (4 + s)/(4 - s). Zeros at infinity map to z = -1, and the gain is multiplied by real(prod(4 - zeros)/prod(4 - poles)). (5) Build b = k * poly(zeros) and a = poly(poles), taking real parts; a[0] must equal 1. Check that the filter has unit gain at the centre frequency. Then run the recursion c[n] = sum_i b[i]*z[n-i] - sum_{j>=1} a[j]*c[n-j], with values before the start treated as 0. Drop the first return, which is NaN. If fewer than about 120 returns are available, hold SPY at 0.5. Treat ties (m == 0) as 0.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review spectral-leadlag-overlay-shaw-2026 --match yes` (or `--match no --note "..."`)
