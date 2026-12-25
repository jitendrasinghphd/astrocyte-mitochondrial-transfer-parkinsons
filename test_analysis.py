import pandas as pd
import pytest
from analysis import calibrate, gap

m = pd.read_csv("marks.csv")


def test_study_shape():
    assert len(calibrate(m)) == 32
    assert m.groupby("panel").size().tolist() == [6, 6, 5, 5, 5, 5]


def test_outside_axis():
    with pytest.raises(ValueError):
        calibrate(m.assign(y=m.zero + 1))


def test_duplicates():
    with pytest.raises(ValueError):
        calibrate(pd.concat([m, m.iloc[:1]]))


def test_midpoint():
    d = calibrate(m.assign(y=(m.zero + m.top) / 2))
    assert (d.estimate - d.maximum / 2).abs().max() < 1e-7
    with pytest.raises(ValueError):
        gap(d)


def test_bounds_and_order():
    g = gap(calibrate(m.sample(frac=1, random_state=10)))
    assert (g.low < g.gap_pct).all() and (g.high > g.gap_pct).all()
    assert g.gap_pct.round(1).tolist() == [55.5, 76.8, 89.2, 75.3]
