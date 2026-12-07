"""
SPECTRA – Satellite Platform for Environmental Chemistry, Tracking and Regional Analysis
un progetto Officina Scientifica

Avvio:  streamlit run app.py
"""

import streamlit as st

import motore as m
from interfaccia import pagina_modulo
from moduli import INDICATORI, MODULI

st.set_page_config(page_title="SPECTRA", page_icon="🛰️", layout="wide")


def segreto(chiave: str, predefinito=None):
    """Legge un valore dai Secrets di Streamlit senza errori se non esistono."""
    try:
        return st.secrets[chiave] if chiave in st.secrets else predefinito
    except Exception:  # noqa: BLE001
        return predefinito


# ---------------------------------------------------------------------------
# Barra laterale comune a tutte le pagine
# ---------------------------------------------------------------------------

chiave_json = segreto("gee_service_account_json") or segreto("gee_service_account")
with st.sidebar:
    st.markdown("### 🛰️ SPECTRA")
    st.caption("Satellite Platform for Environmental Chemistry, Tracking and Regional Analysis")
    st.radio("Fonte dei dati", ["Dimostrativa (dati di esempio)", "Dati reali (Earth Engine)"],
             index=1 if chiave_json else 0, key="modalita",
             help="La modalità dimostrativa serve a provare l'interfaccia: i numeri sono inventati.")
    if st.session_state["modalita"].startswith("Dati reali"):
        st.text_input("Progetto Google Cloud", value=segreto("gee_project", ""), key="progetto",
                      help="Il nome del progetto registrato su Earth Engine.")

errore_ee = None
if st.session_state["modalita"].startswith("Dati reali"):
    if not st.session_state.get("progetto"):
        errore_ee = "manca il nome del progetto Google Cloud"
    elif not st.session_state.get("ee_pronto"):
        errore_ee = m.inizializza_earth_engine(st.session_state["progetto"], chiave_json)
        st.session_state["ee_pronto"] = errore_ee is None


# ---------------------------------------------------------------------------
# Pagine
# ---------------------------------------------------------------------------

def home():
    st.title("🛰️ SPECTRA")
    st.markdown("##### **S**atellite **P**latform for **E**nvironmental **C**hemistry, **T**racking and **R**egional **A**nalysis")
    st.markdown(
        "L'Italia vista dai satelliti: aria, acqua, fuoco, calore, neve e luci, regione per regione e mese per mese. "
        "Dati aperti dei programmi Copernicus (Unione europea ed ESA), NASA e NOAA, trasformati in mappe da esplorare."
    )
    st.caption("Un progetto Officina Scientifica · codice aperto")
    st.divider()
    colonne = st.columns(3)
    for i, modulo in enumerate(MODULI):
        with colonne[i % 3].container(border=True):
            st.markdown(f"### {modulo['icona']} {modulo['nome']}")
            st.markdown(modulo["descrizione"])
            indicatori = " · ".join(INDICATORI[x]["nome"] for x in modulo["indicatori"])
            st.caption(indicatori)
            st.page_link(PAGINE[modulo["id"]], label=f"Apri {modulo['nome']}", icon="➡️")
    st.divider()
    st.markdown(
        "**Come si usa.** Ogni sezione ha tre schede: la **mappa dell'Italia** a livelli di colore con "
        "l'animazione nel tempo, i **luoghi nel tempo** (città, laghi, foreste, montagne) e la **spiegazione** "
        "di che cosa misura il satellite."
    )


def _pagina(modulo):
    def mostra():
        if errore_ee:
            st.info(f"Earth Engine non collegato ({errore_ee}): uso solo i dati già precalcolati nella cartella dati/.")
        pagina_modulo(modulo)
    mostra.__name__ = f"pagina_{modulo['id']}"
    return mostra


PAGINE = {mod["id"]: st.Page(_pagina(mod), title=mod["nome"], icon=mod["icona"], url_path=mod["id"]) for mod in MODULI}
navigazione = st.navigation([st.Page(home, title="SPECTRA", icon="🛰️", default=True), *PAGINE.values()])
navigazione.run()

st.sidebar.divider()
st.sidebar.caption("Dati: Copernicus (UE/ESA), NASA, NOAA, Google Earth Engine. "
                   "Confini: ISTAT tramite openpolis (CC BY).")
