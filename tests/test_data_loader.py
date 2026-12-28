from io import StringIO
import pandas as pd
import pytest
from data_loader import read_price_csv, sample_data


def test_bundled_data():
    data = sample_data()
    assert data.shape[1] == 5
    assert len(data) > 90
    assert data.index.is_unique and data.index.is_monotonic_increasing
    assert (data > 0).all().all()


def test_upload_sorts_and_prefers_adjusted_close():
    raw = StringIO("Date,Adj Close,Close\n2020-01-05,14,15\n2020-01-01,10,20\n2020-01-03,12,20\n2020-01-04,13,20\n2020-01-02,11,20")
    prices = read_price_csv(raw)
    assert prices.tolist() == [10, 11, 12, 13, 14]
    assert isinstance(prices.index, pd.DatetimeIndex)


@pytest.mark.parametrize("raw", [
    "date,close\n2020-01-01,10\n2020-01-01,11\n2020-01-03,12\n2020-01-04,13\n2020-01-05,14",
    "date,close\n2020-01-01,10\n2020-01-02,x\n2020-01-03,12\n2020-01-04,13\n2020-01-05,14",
    "foo,bar\n1,2\n2,3\n3,4\n4,5\n5,6",
])
def test_bad_uploads(raw):
    with pytest.raises(ValueError):
        read_price_csv(StringIO(raw))
