# AI Research Intensity in Earnings Calls (`air-index-soto-2025`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Research in Commotion: Measuring AI Research and Development through Conference Call Transcripts (Paul E. Soto, 2025). https://doi.org/10.17016/feds.2025.011
- Found by: openalex (`doi:10.17016/feds.2025.011`); text used: open-access PDF (https://www.federalreserve.gov/econres/feds/files/2025011pap.pdf), read in memory, references and proofs removed (4,364 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The tradable idea (buy firms whose earnings calls closely resemble AI research, since their returns after the call are higher) depends entirely on the text of call transcripts and academic abstracts. Daily prices cannot approximate that signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review air-index-soto-2025 --match yes` (or `--match no --note "..."`)
