"""Lasting og validering av restaurantdata for Prosjekt CPKM."""

import re
from pathlib import Path

import pandas as pd

DATAFIL = Path(__file__).parent / "data" / "restaurants.csv"

OBLIGATORISKE = [
    "Restaurant", "By", "Land", "Stjerner", "Breddegrad", "Lengdegrad",
    "Besøk", "Sum stjerner",
]
VALGFRIE = ["Besøksår", "Notat"]


def last_data(sti: Path = DATAFIL) -> pd.DataFrame:
    """Les CSV-fila. Valfrie kolonnar som manglar eller er tomme blir tom tekst."""
    df = pd.read_csv(sti, encoding="utf-8")
    for kol in VALGFRIE:
        if kol not in df.columns:
            df[kol] = ""
        df[kol] = df[kol].fillna("").astype(str).str.strip()
    return df


def tolk_ar(tekst: str) -> list[int]:
    """«2023, 2025» -> [2023, 2025]. Tom tekst gir tom liste."""
    delar = re.split(r"[;,]", tekst or "")
    return [int(d.strip()) for d in delar if d.strip().isdigit()]


def valider(df: pd.DataFrame) -> list[str]:
    """Returner ei liste med feilmeldingar (tom liste = alt OK)."""
    feil: list[str] = []

    manglar = [k for k in OBLIGATORISKE if k not in df.columns]
    if manglar:
        return [f"Manglar kolonnar: {', '.join(manglar)}"]

    for kol in OBLIGATORISKE:
        tomme = df[df[kol].isna() | (df[kol].astype(str).str.strip() == "")]
        for _, rad in tomme.iterrows():
            feil.append(f"{rad['Restaurant']!r}: kolonnen {kol!r} er tom")
    if feil:
        return feil

    for namn in df.loc[df["Restaurant"].duplicated(), "Restaurant"]:
        feil.append(f"Dublett: {namn!r}")

    for _, rad in df.iterrows():
        namn = rad["Restaurant"]
        if rad["Stjerner"] not in (1, 2, 3):
            feil.append(f"{namn!r}: Stjerner må vere 1, 2 eller 3 (er {rad['Stjerner']})")
        if not -90 <= rad["Breddegrad"] <= 90:
            feil.append(f"{namn!r}: ugyldig Breddegrad {rad['Breddegrad']}")
        if not -180 <= rad["Lengdegrad"] <= 180:
            feil.append(f"{namn!r}: ugyldig Lengdegrad {rad['Lengdegrad']}")
        if rad["Besøk"] < 1:
            feil.append(f"{namn!r}: Besøk må vere minst 1")
        if not 0 <= rad["Sum stjerner"] <= 3 * rad["Besøk"]:
            feil.append(f"{namn!r}: Sum stjerner ({rad['Sum stjerner']}) er umogleg for {rad['Besøk']} besøk")
        if rad["Besøk"] == 1 and rad["Sum stjerner"] != rad["Stjerner"]:
            feil.append(f"{namn!r}: med eitt besøk må Sum stjerner vere lik Stjerner")
        if "Besøksår" in df.columns and rad["Besøksår"]:
            ar = tolk_ar(rad["Besøksår"])
            if len(ar) != rad["Besøk"]:
                feil.append(f"{namn!r}: Besøksår har {len(ar)} år, men Besøk er {rad['Besøk']}")
            if any(not 1990 <= a <= 2100 for a in ar):
                feil.append(f"{namn!r}: urimeleg årstal i Besøksår")
    return feil
