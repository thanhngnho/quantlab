from datetime import date
from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_streamlit_controls():
    app = AppTest.from_file(str(Path(__file__).parents[1] / "app.py")).run(timeout=20)
    assert not app.exception
    original_value = app.metric[0].value
    app.selectbox[0].select("MSFT").run(timeout=20)
    assert not app.exception
    assert app.metric[0].value != original_value
    app.date_input[0].set_value((date(2018,1,1), date(2018,1,29))).run(timeout=20)
    assert not app.exception
    assert len(app.metric) == 4
