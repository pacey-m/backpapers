"""engine/margin.py: what a broker lets an account hold, and that choosing too much still fails."""
import pandas as pd
import pytest

from engine import backtest as bt
from engine import margin


def _day(**weights) -> pd.DataFrame:
    return pd.DataFrame([weights], index=pd.to_datetime(["2020-03-16"]))


def test_long_and_short_positions_tie_up_their_share():
    assert margin.used(_day(A=1.0, B=-1.0)).iloc[0] == pytest.approx(0.55)
    assert margin.used(_day(A=0.0, B=0.0)).iloc[0] == 0.0


def test_the_broker_steps_in_at_400_percent_long_and_333_percent_short():
    assert margin.used(_day(A=4.0)).iloc[0] == pytest.approx(1.0)
    assert margin.used(_day(A=-3.3)).iloc[0] < 1.0 < margin.used(_day(A=-3.4)).iloc[0]


def test_positions_that_drifted_past_the_limit_are_fine_but_choosing_them_is_not():
    drifted = {"A": 1.4, "B": -1.3}
    assert margin.used(_day(**drifted)).iloc[0] < 1.0
    with pytest.raises(bt.StrategyError, match="exceeds MAX_GROSS_LEVERAGE"):
        bt.check_weights(drifted, ["A", "B"], pd.Timestamp("2020-03-16"))
