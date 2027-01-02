# High-Frequency Combo (Industry Momentum plus Industry-Relative Reversal) with 10%/50% Buy/Hold Spread (`hf-combo-buy-hold-novy-marx-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Taxonomy of Anomalies and Their Trading Costs (Robert Novy‐Marx, Mihail Velikov, 2016). https://doi.org/10.1093/rfs/hhv063
- Found by: openalex (`doi:10.1093/rfs/hhv063#high-frequency-combo-with-10-50-buy-hold-spread`); text used: full text (https://www.nber.org/papers/w20721.pdf), read in memory, references and proofs removed (4,460 characters)
- One of several strategies in this paper: High-frequency combo with 10%/50% buy/hold spread: Monthly long-short, value-weighted spread on the sum of ranks on industry momentum (past month's industry return) and industry-relative reversal (stock's past month minus its industry's), using Fama-French 49 industries; enter at the extreme 10% and hold until leaving the extreme 50%.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests the High-frequency Combo with a 10%/50% buy/hold spread (Table 8, Panel B). It can be built from S&P 500 prices, market values and SIC codes, with the S&P 500 standing in for all US stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix A.1, Anomaly Construction); our own choice: S&P 500 members instead of all stocks, forced by data.
- Rule 2: found in the paper (Appendix A.1.3, Industry Momentum); our own choice: Start-of-month market value as the industry weight.
- Rule 3: found in the paper (Appendix A.1.3, Industry Relative Reversals)
- Rule 4: found in the paper (Appendix A.1.3, High-Frequency Combo); our own choice: Average ranks for ties.
- Rule 5: found in the paper (Table 8 caption and Section 5.3); our own choice: Breakpoints from S&P 500 members instead of NYSE stocks.
- Rule 6: found in the paper (Section 5.3); our own choice: Closing positions in stocks that stop being eligible.
- Rule 7: found in the paper (Appendix A.1); our own choice: Monthly reset of weights to one unit per side.

## Notes from extraction to coding
Month-end closes: use the last session of the previous calendar month in the price window. Percentile: rank the combo score ascending with average ties and divide by the number of eligible stocks, giving p. New long if p > 0.90, keep long if p > 0.50. New short if p <= 0.10, keep short if p <= 0.50. Read current holdings from the positions the engine passes in (the sign of the weight). A position that flips goes through the entry rule for the other side (it must be in that side's extreme 10%). If one side is empty, leave that side at zero. Rebalance every month, never return 'no change'.

Fama-French 49 SIC mapping (inclusive ranges; anything unmatched goes to Other):
1 Agric: 100-299, 700-799, 910-919, 2048
2 Food: 2000-2046, 2050-2063, 2070-2079, 2090-2092, 2095, 2098-2099
3 Soda: 2064-2068, 2086-2087, 2096-2097
4 Beer: 2080, 2082-2085
5 Smoke: 2100-2199
6 Toys: 920-999, 3650-3652, 3732, 3930-3931, 3940-3949
7 Fun: 7800-7833, 7840-7841, 7900, 7910-7911, 7920-7933, 7940-7949, 7980, 7990-7999
8 Books: 2700-2749, 2770-2771, 2780-2799
9 Hshld: 2047, 2391-2392, 2510-2519, 2590-2599, 2840-2844, 3160-3161, 3170-3172, 3190-3199, 3229-3231, 3260, 3262-3263, 3269, 3630-3639, 3750-3751, 3800, 3860-3861, 3870-3873, 3910-3911, 3914-3915, 3960-3962, 3991, 3995
10 Clths: 2300-2390, 3020-3021, 3100-3111, 3130-3131, 3140-3151, 3963-3965
11 Hlth: 8000-8099
12 MedEq: 3693, 3840-3851
13 Drugs: 2830-2831, 2833-2836
14 Chems: 2800-2829, 2850-2879, 2890-2899
15 Rubbr: 3031, 3041, 3050-3053, 3060-3099
16 Txtls: 2200-2284, 2290-2295, 2297-2299, 2393-2395, 2397-2399
17 BldMt: 800-899, 2400-2439, 2450-2459, 2490-2499, 2660-2661, 2950-2952, 3200, 3210-3211, 3240-3241, 3250-3259, 3261, 3264, 3270-3275, 3280-3281, 3290-3293, 3295-3299, 3420-3433, 3440-3442, 3446, 3448-3452, 3490-3499, 3996
18 Cnstr: 1500-1511, 1520-1549, 1600-1799
19 Steel: 3300, 3310-3317, 3320-3325, 3330-3341, 3350-3357, 3360-3399
20 FabPr: 3400, 3443-3444, 3460-3479
21 Mach: 3510-3536, 3538, 3540-3569, 3580-3582, 3585-3586, 3589-3599
22 ElcEq: 3600, 3610-3613, 3620-3621, 3623-3629, 3640-3646, 3648-3649, 3660, 3690-3692, 3699
23 Autos: 2296, 2396, 3010-3011, 3537, 3647, 3694, 3700, 3710-3711, 3713-3716, 3790-3792, 3799
24 Aero: 3720-3721, 3723-3725, 3728-3729
25 Ships: 3730-3731, 3740-3743
26 Guns: 3480-3489, 3760-3769, 3795
27 Gold: 1040-1049
28 Mines: 1000-1039, 1050-1119, 1400-1499
29 Coal: 1200-1299
30 Oil: 1300, 1310-1339, 1370-1382, 1389, 2900-2912, 2990-2999
31 Util: 4900-4949
32 Telcm: 4800-4899
33 PerSv: 7020-7021, 7030-7033, 7200-7212, 7214-7217, 7219-7299, 7395, 7500, 7510-7515, 7520-7549, 7600-7699, 8100-8499, 8600-8699, 8800-8899
34 BusSv: 2750-2759, 3993, 4220-4229, 7218, 7300-7369, 7374, 7376-7385, 7389-7394, 7396-7397, 7399, 7519, 8700-8748, 8900-8999
35 Hardw: 3570-3579, 3680-3689, 3695
36 Softw: 7370-7373, 7375
37 Chips: 3622, 3661-3666, 3669-3679, 3810, 3812
38 LabEq: 3811, 3820-3827, 3829-3839
39 Paper: 2520-2549, 2600-2639, 2670-2699, 2760-2761, 3950-3955
40 Boxes: 2440-2449, 2640-2659, 3220-3221, 3410-3412
41 Trans: 4000-4013, 4040-4049, 4100, 4110-4121, 4130-4131, 4140-4151, 4170-4173, 4190-4200, 4210-4219, 4230-4231, 4240-4249, 4400-4799
42 Whlsl: 5000-5199
43 Rtail: 5200-5736, 5750-5799, 5900-5999
44 Meals: 5800-5829, 5890-5899, 7000-7019, 7040-7049, 7213
45 Banks: 6000-6199
46 Insur: 6300-6411
47 RlEst: 6500-6553
48 Fin: 6200-6299, 6700-6799
49 Other: 4950-4961, 4970-4971, 4990-4991 and all unmatched codes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hf-combo-buy-hold-novy-marx-2016 --match yes` (or `--match no --note "..."`)
