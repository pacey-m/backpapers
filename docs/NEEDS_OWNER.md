# A decision for the owner (weekly check, 2026-12-26)

**What is wrong.** A test turns away sound strategies. From 20 to 26 December it rejected 19 of them.

A strategy may ask for at most 2.0 times the account (for example 100% long and 100% short), and the engine
already stops anything above that. The test (`tests/test_strategies.py`) also fails a strategy if, on made-up
random prices, its positions later *drift* above 2.4 times the account between two rebalances. Strategies that
use the full 2.0 cross that line by chance, mostly on a few days (highest seen: 2.65). All 19 were run again for
this check, and each went over the line that way.

**Options.**

1. **Recommended: remove that one line** of the test, then bring the 19 back from their saved drafts
   (`pipeline/review/failed/`). The engine's 2.0 limit stays. What is lost: nothing checks drift any more.
2. Keep the test and tell the AI to aim lower (80% long, 80% short). No check gets weaker, but new strategies
   would be smaller than their papers describe, and it would not rule the problem out.
3. Leave it. About 1.5% of the strategies built in that week were lost this way.

**Nothing is lost for good while this waits:** the drafts are saved.

**To answer:** start a Claude session on `backpapers` and `backpapers-data` and say which option. That session
deletes this file, which stops the daily email.
