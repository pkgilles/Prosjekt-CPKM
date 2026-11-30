from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "Prosjekt_CPKM.py")


def test_appen_startar_utan_feil():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.metric) == 4


def test_filter_pa_land_endrar_oppsummeringa():
    at = AppTest.from_file(APP, default_timeout=60).run()
    totalt = int(at.metric[0].value)
    land = at.multiselect[1]
    land.set_value([land.options[0]]).run()
    assert not at.exception, [e.value for e in at.exception]
    assert int(at.metric[0].value) < totalt
