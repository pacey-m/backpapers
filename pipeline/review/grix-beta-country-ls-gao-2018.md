# Tail-Risk-Concern Beta Sort on Country ETFs (VIX proxy) (`grix-beta-country-ls-gao-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Tail Risk Concerns Everywhere (George P. Gao, Xiaomeng Lu, Zhaogang Song, 2018). https://doi.org/10.1287/mnsc.2017.2949
- Found by: openalex (`doi:10.1287/mnsc.2017.2949`); text used: abstract only (open-access PDF: HTTP 403 for https://ink.library.smu.edu.sg/context/lkcsb_research/article/8925/viewcontent/ssrn_2606345.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's GRIX index needs option prices, which are not available. The core idea of sorting assets by their beta to a global tail-risk concern factor can be approximated with ^VIX changes on country ETFs. This is a loose, abstract-only proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log changes of ^VIX and simple ETF returns on common dates. Skip ETFs with missing data in the window. Weight on ^VIX must stay 0. If fewer than 10 ETFs have valid betas, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review grix-beta-country-ls-gao-2018 --match yes` (or `--match no --note "..."`)
