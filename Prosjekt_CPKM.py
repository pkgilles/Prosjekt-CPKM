import html

import folium
import pandas as pd
import streamlit as st
from folium.plugins import MarkerCluster
from streamlit_folium import st_folium

from cpkm_data import last_data, tolk_ar

# Sideoppsett (må vera fyrste Streamlit-kall)
st.set_page_config(page_title="Michelin-reisa", page_icon="⭐", layout="wide")

# Restaurantdata ligg i data/restaurants.csv (sjå README.md).
# Breddegrad = latitude, Lengdegrad = longitude.
# 'Stjerner' = stjerner restauranten hadde då vi åt der (ikkje dagens Michelin-status).
# 'Sum stjerner' blir lagt inn for hand: stjerner ved kvart besøk summert.


@st.cache_data
def hent_data() -> pd.DataFrame:
    return last_data()


data = hent_data()

# Fargekoding: bronse / sølv / gull for 1 / 2 / 3 stjerner
STJERNEFARGER = {1: "#cd7f32", 2: "#c0c0c0", 3: "#ffd700"}

# Kartutsnitt: [[sør, vest], [nord, aust]]. «Alle valde» tilpassar seg filteret.
REGIONAR = {
    "Europa": [[36, -10], [64, 26]],
    "Noreg": [[58, 4], [64, 12]],
    "Japan": [[34, 134], [36, 141]],
    "Alle valde": None,
}

ESRI_MORKT = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/"
    "World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
)


def markor_ikon(stjerner: int) -> folium.DivIcon:
    """Rund markør fylt med bronse/sølv/gull, med stjernetalet i."""
    farge = STJERNEFARGER[stjerner]
    ikon_html = (
        f'<div style="background:{farge};color:#1e1e1e;border:2px solid #ffffff;'
        "border-radius:50%;width:32px;height:32px;display:flex;align-items:center;"
        "justify-content:center;font-weight:700;font-size:13px;"
        f'box-shadow:0 0 5px #000;">{stjerner}★</div>'
    )
    return folium.DivIcon(html=ikon_html, icon_size=(32, 32), icon_anchor=(16, 16))


def popup_html(rad: pd.Series) -> str:
    linjer = [
        f"<strong>{html.escape(rad['Restaurant'])}</strong>",
        f"{html.escape(rad['By'])}, {html.escape(rad['Land'])}",
        f"Stjerner: {'⭐' * int(rad['Stjerner'])}",
        f"Besøk: {int(rad['Besøk'])}",
        f"Totalt: {int(rad['Sum stjerner'])}",
    ]
    if rad["Besøksår"]:
        linjer.append(f"År: {html.escape(rad['Besøksår'])}")
    if rad["Notat"]:
        linjer.append(f"<em>{html.escape(rad['Notat'])}</em>")
    return (
        '<div style="width: 250px; font-size: 16px; background-color: #333333; '
        'color: #e0e0e0; padding: 10px; border-radius: 5px;">'
        + "<br>".join(linjer)
        + "</div>"
    )


# Overskrift
st.markdown(
    "<h1 style='text-align: center;'>Christina og Per Kristians Michelin-reise</h1>",
    unsafe_allow_html=True,
)
st.write("Her er alle restaurantene vi har besøkt:")

# Filter
kol_stjerner, kol_land = st.columns(2)
stjernevalg = kol_stjerner.multiselect(
    "Velg antall stjerner for restauranter å vise:",
    options=[1, 2, 3],
    default=[1, 2, 3],
)
alle_land = sorted(data["Land"].unique())
landvalg = kol_land.multiselect(
    "Velg land å vise:",
    options=alle_land,
    default=alle_land,
)

region = st.radio("Kartutsnitt:", list(REGIONAR), horizontal=True)

filtered_data = data[data["Stjerner"].isin(stjernevalg) & data["Land"].isin(landvalg)]

if filtered_data.empty:
    st.info("Ingen restauranter matcher filtera.")
else:
    # Kart med mørkt tema. Esri-flisene krev ingen API-nøkkel.
    # Kartlag-knappen (oppe til høgre) lèt deg byte til standardkart om det mørke ikkje lastar.
    m = folium.Map(location=[50, 15], zoom_start=4, tiles=None, control_scale=True)
    folium.TileLayer(
        tiles=ESRI_MORKT,
        attr="Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ",
        name="Mørkt kart (Esri)",
        max_zoom=16,
    ).add_to(m)
    folium.TileLayer(
        "OpenStreetMap", name="Standardkart (OpenStreetMap)", show=False
    ).add_to(m)

    # Samlar tette markørar (t.d. i Oslo) til ei gruppe som opnar seg ved zooming
    gruppe = MarkerCluster(name="Restaurantar", options={"maxClusterRadius": 45}).add_to(m)

    for _, rad in filtered_data.iterrows():
        folium.Marker(
            location=[rad["Breddegrad"], rad["Lengdegrad"]],
            popup=folium.Popup(popup_html(rad), max_width=300),
            tooltip=rad["Restaurant"],
            icon=markor_ikon(int(rad["Stjerner"])),
        ).add_to(gruppe)

    folium.LayerControl(collapsed=True).add_to(m)

    grenser = REGIONAR[region]
    if grenser is None:
        grenser = filtered_data[["Breddegrad", "Lengdegrad"]].values.tolist()
    m.fit_bounds(grenser, padding=(30, 30))

    # Vis kartet (responsivt, og utan omlasting ved panorering/zoom).
    # Nøkkelen gjer at kartet blir bygd på nytt når filter eller utsnitt endrar seg.
    kart_nokkel = "kart-{}-{}-{}".format(
        region,
        "".join(str(s) for s in sorted(stjernevalg)),
        "|".join(sorted(landvalg)),
    )
    st_folium(m, use_container_width=True, returned_objects=[], key=kart_nokkel)

# Oppsummering som nøkkeltal
st.write("### Oppsummering")
kol1, kol2, kol3, kol4 = st.columns(4)
kol1.metric("Restauranter besøkt", filtered_data.shape[0])
kol2.metric("Stjerner totalt", int(filtered_data["Sum stjerner"].sum()))
kol3.metric("Stjerner (uten gjentak)", int(filtered_data["Stjerner"].sum()))
kol4.metric("Antall besøk", int(filtered_data["Besøk"].sum()))

if not filtered_data.empty:
    st.write("### Stjerner per land")
    per_land = (
        filtered_data.groupby("Land")["Sum stjerner"].sum().sort_values(ascending=False)
    )
    st.bar_chart(per_land)

    # Vist berre når Besøksår er fylt ut i CSV-fila
    ar = [a for tekst in filtered_data["Besøksår"] for a in tolk_ar(tekst)]
    if ar:
        st.write("### Besøk per år")
        st.bar_chart(pd.Series(ar).value_counts().sort_index())

    with st.expander("Vis alle restauranter"):
        kolonnar = ["Restaurant", "By", "Land", "Stjerner", "Besøk", "Sum stjerner"]
        for valfri in ("Besøksår", "Notat"):
            if (filtered_data[valfri] != "").any():
                kolonnar.append(valfri)
        st.dataframe(
            filtered_data[kolonnar].sort_values(["Land", "By", "Restaurant"]),
            hide_index=True,
            use_container_width=True,
        )
