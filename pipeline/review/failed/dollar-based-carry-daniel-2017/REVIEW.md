# G10 Dollar-Based Carry (Sign of Rate Differential vs USD) (`dollar-based-carry-daniel-2017`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a G10 dollar-based carry portfolio: long currencies whose interest rate is above the US rate and short those below, with the pair prices and rate differentials provided by the engine. I implemented this from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's per-pair interest-rate difference (base minus quote) at the decision date. For USD_xxx pairs the foreign currency is the quote, so the foreign-minus-USD differential is minus the pair's difference. Go long a pair when base rate > quote rate, short when lower. With this convention the pair-level sign is simply sign(rate_diff) for every pair, so weight = sign(diff)/9 for all nine.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dollar-based-carry-daniel-2017 --match yes` (or `--match no --note "..."`)
