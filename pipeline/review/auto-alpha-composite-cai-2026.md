# Auto-Alpha Max-ICIR Composite Top-300 Portfolio (China A-shares) (`auto-alpha-composite-cai-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Auto-Alpha: A Framework for Autonomous Factor Research (Hui Cai, Kangcheng Deng, Tianyi Ma, Qixuan Yang, Jiacheng Lu, Rui Sun, Beidi Luan, Jing Li, Zuo Bai, 2026). https://arxiv.org/abs/2611.25732
- Found by: arxiv (`arxiv:2611.25732`); text used: arXiv HTML (https://arxiv.org/html/2611.25732)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's strategy is a weekly long-only Top-300 portfolio of Chinese A-shares, ranked by a combination of 105 machine-generated factors. The factor definitions are not published, and many of them need accounting statements, earnings announcements, order-size money flows, turnover, volume and intraday bars. No free daily price series can reproduce that signal.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.763, annual return: 0.1681, annual vol: 0.2426
- Where: Table 3 (Section 5.5): Max-ICIR Top 300 weekly portfolio, net of fees and slippage, 2020-01-02 to 2026-11-03. Sharpe uses a zero risk-free rate; annualised with 252 days.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review auto-alpha-composite-cai-2026 --match yes` (or `--match no --note "..."`)
