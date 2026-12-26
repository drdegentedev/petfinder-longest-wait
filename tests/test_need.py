import numpy as np
import pytest

from petfund.need import SPEED_DAYS, expected_days, funding_gap


def test_certain_class_gives_its_representative_days():
    for speed, days in enumerate(SPEED_DAYS):
        probs = np.zeros(5)
        probs[speed] = 1.0
        assert expected_days(probs) == pytest.approx(days)


def test_representative_days_follow_the_published_bands():
    # 0: same day, 1: 1-7 days, 2: 8-30, 3: 31-90, 4: not adopted after 100 days
    assert SPEED_DAYS == (0.0, 4.0, 19.0, 60.5, 100.0)


def test_expected_days_is_probability_weighted():
    assert expected_days([0.5, 0.0, 0.0, 0.0, 0.5]) == pytest.approx(50.0)


def test_expected_days_accepts_one_row_per_listing():
    probs = np.array([[1, 0, 0, 0, 0], [0, 0, 0, 0, 1]], dtype=float)
    np.testing.assert_allclose(expected_days(probs), [0.0, 100.0])


@pytest.mark.parametrize(
    "probs",
    [[0.5, 0.5, 0.5, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0], [1.2, -0.2, 0.0, 0.0, 0.0]],
)
def test_expected_days_rejects_invalid_distributions(probs):
    with pytest.raises(ValueError):
        expected_days(probs)


def test_funding_gap_is_days_times_daily_cost():
    assert funding_gap(50.0, daily_cost=8.0) == pytest.approx(400.0)


def test_funding_gap_rejects_negative_cost():
    with pytest.raises(ValueError):
        funding_gap(50.0, daily_cost=-1.0)
