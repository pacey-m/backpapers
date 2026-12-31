# Long-Term Reversal in Commodity Futures (`ltr-commodity-futures-hsieh-2011`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Tests of the Overreaction Hypothesis and the Timing of Mean Reversals on the JSE Securities Exchange (JSE): the Case of South Africa (Heng-Hsing Hsieh, Kathleen Hodnett, 2011). https://www.econstor.eu/bitstream/10419/49035/1/665966563.pdf
- Found by: openalex (`title:tests of the overreaction hypothesis and the timing of mean reversals on the jse securities exchange jse the case of south africa#long-term-reversal-in-commodity-futures`); text used: full text (https://www.scienpress.com/Upload/JAFB%2fVol%201_1_5.pdf), read in memory, references and proofs removed (2,302 characters)
- One of several strategies in this paper: Long-term reversal in commodity futures: The same contrarian rule on commodity futures (CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F, TT=F): each month, buy the markets with the lowest past return over about 30 months and short those with the highest, in equal dollar amounts.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's contrarian rule (buy long-term losers, short long-term winners, re-formed monthly) needs only past returns, so it can be applied to commodity futures. The 60-month formation period must be shortened to fit the engine's price history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Research Methodology, p. 117); our own choice: The commodity futures universe, which replaces the paper's JSE shares.
- Rule 2: found in the paper (Section 3, Equation 1, p. 114); our own choice: 32-month formation period instead of 60 months.
- Rule 3: found in the paper (Section 3, p. 115); our own choice: Using a fifth of the markets to match 20 of 100 shares.
- Rule 4: found in the paper (Section 3, p. 117); our own choice: Sizing each side at 100% of NAV.

## Notes from extraction to coding
Take the last available close of each calendar month within the history window. The base price is the month-end close 32 calendar months before the current month (33 month-end points including the current one). A market is valid only if it has a close in both that base month and the current month; forward-fill nothing across longer gaps. The number per side is k = max(1, round(N_valid / 5)), with weights +1/k for losers and -1/k for winners. If fewer than 5 markets are valid, hold nothing. Break ties by ticker order. Prices are back-adjusted, so use only the ratio. If a base price is zero or negative, treat that market as invalid.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ltr-commodity-futures-hsieh-2011 --match yes` (or `--match no --note "..."`)
