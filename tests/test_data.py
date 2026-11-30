import pandas as pd

from cpkm_data import last_data, tolk_ar, valider


def test_restaurantdata_er_gyldig():
    feil = valider(last_data())
    assert feil == [], "\n".join(feil)


def test_valider_fangar_feil():
    df = pd.DataFrame([
        {"Restaurant": "A", "By": "X", "Land": "Y", "Stjerner": 4, "Breddegrad": 95.0,
         "Lengdegrad": 10.0, "Besøk": 1, "Sum stjerner": 4, "Besøksår": "", "Notat": ""},
        {"Restaurant": "A", "By": "X", "Land": "Y", "Stjerner": 1, "Breddegrad": 10.0,
         "Lengdegrad": 10.0, "Besøk": 2, "Sum stjerner": 1, "Besøksår": "2024", "Notat": ""},
    ])
    feil = " ".join(valider(df))
    assert "Dublett" in feil
    assert "Stjerner må vere" in feil
    assert "ugyldig Breddegrad" in feil
    assert "Besøksår har 1 år" in feil


def test_manuell_sum_stjerner_for_fleire_besok_er_lov():
    # Kontrast-tilfellet: 2 stjerner no, men berre 1 ved første besøk (sum 3)
    df = pd.DataFrame([
        {"Restaurant": "K", "By": "Oslo", "Land": "Noreg", "Stjerner": 2, "Breddegrad": 59.9,
         "Lengdegrad": 10.7, "Besøk": 2, "Sum stjerner": 3, "Besøksår": "", "Notat": ""},
    ])
    assert valider(df) == []


def test_tolk_ar():
    assert tolk_ar("2023, 2025") == [2023, 2025]
    assert tolk_ar("2024") == [2024]
    assert tolk_ar("") == []
