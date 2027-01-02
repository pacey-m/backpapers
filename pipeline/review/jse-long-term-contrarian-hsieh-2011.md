# Five-Year Winner/Loser Reversal on JSE Shares (`jse-long-term-contrarian-hsieh-2011`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Tests of the Overreaction Hypothesis and the Timing of Mean Reversals on the JSE Securities Exchange (JSE): the Case of South Africa (Heng-Hsing Hsieh, Kathleen Hodnett, 2011). https://www.econstor.eu/bitstream/10419/49035/1/665966563.pdf
- Found by: openalex (`title:tests of the overreaction hypothesis and the timing of mean reversals on the jse securities exchange jse the case of south africa`); text used: full text (https://www.scienpress.com/Upload/JAFB%2fVol%201_1_5.pdf), read in memory, references and proofs removed (2,302 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper trades only individual South African shares listed on the JSE, which our data does not cover, so the earlier S&P 500 version with a 2-year lookback was wrong on both market and signal (the authors' main strategy uses 60 months). The library's side entry on commodity futures reversal also has no basis in this paper, which tests no commodity futures, so a person should check it.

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
      `python -m pipeline review jse-long-term-contrarian-hsieh-2011 --match yes` (or `--match no --note "..."`)
