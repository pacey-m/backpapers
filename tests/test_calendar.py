"""NYSE calendar: Context flags and the completed-session cutoff."""
import pandas as pd

from engine import calendar as cal

T = pd.Timestamp


def test_context_flags_known_dates():
    frame = cal.calendar_frame("2018-01-01", "2018-12-31")
    jan2 = cal.context_at(frame, T("2018-01-02"))
    assert jan2.session_of_month == 1 and not jan2.is_month_end
    jan31 = cal.context_at(frame, T("2018-01-31"))
    assert jan31.is_month_end and jan31.sessions_left_in_month == 0
    assert cal.context_at(frame, T("2018-01-29")).sessions_left_in_month == 2
    assert cal.context_at(frame, T("2018-01-05")).is_week_end          # Friday
    assert not cal.context_at(frame, T("2018-01-04")).is_week_end
    # Good Friday 2018-03-30 is a holiday: Thursday 29 March ends both the week and the month.
    mar29 = cal.context_at(frame, T("2018-03-29"))
    assert mar29.is_week_end and mar29.is_month_end


def test_flags_correct_at_end_of_frame():
    # The frame looks past its end date, so the last requested day still knows it is not a month-end.
    frame = cal.calendar_frame("2018-01-01", "2018-01-30")
    assert frame.index[-1] == T("2018-01-30")
    assert frame.loc[T("2018-01-30"), "sessions_left_in_month"] == 1
    assert not frame.loc[T("2018-01-30"), "is_month_end"]


def test_last_completed_session_respects_close_plus_30_minutes():
    # 2018-01-02 closes 21:00 UTC (16:00 New York, winter).
    assert cal.last_completed_session(T("2018-01-02 21:20", tz="UTC")) == T("2017-12-29")
    assert cal.last_completed_session(T("2018-01-02 21:31", tz="UTC")) == T("2018-01-02")
    # Day after Thanksgiving: early close at 13:00 New York = 18:00 UTC.
    assert cal.last_completed_session(T("2018-11-23 18:31", tz="UTC")) == T("2018-11-23")
    assert cal.last_completed_session(T("2018-11-23 18:10", tz="UTC")) == T("2018-11-21")
    # Weekend -> previous Friday.
    assert cal.last_completed_session(T("2018-01-07 12:00", tz="UTC")) == T("2018-01-05")


def test_next_session_skips_holidays():
    assert cal.next_session(T("2017-12-29")) == T("2018-01-02")
