"""
SPECTRA – Satellite Platform for Environmental Chemistry, Tracking and Regional Analysis
un progetto Officina Scientifica

Avvio:  streamlit run app.py
"""

import json

import streamlit as st

import motore as m
from interfaccia import applica_stile, hero, kpi, pagina_modulo
from moduli import INDICATORI, MODULI

st.set_page_config(page_title="SPECTRA · L'Italia vista dai satelliti", page_icon="🛰️", layout="wide")
applica_stile()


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


def _progetto_della_chiave(chiave) -> str:
    """L'ID del progetto scritto dentro la chiave JSON: è sempre quello giusto per l'account di servizio."""
    try:
        info = json.loads(chiave) if isinstance(chiave, str) else dict(chiave)
        return info.get("project_id", "")
    except Exception:  # noqa: BLE001
        return ""


# Il progetto si prende dalla chiave; gee_project nei Secrets serve solo se la chiave non c'è
PROGETTO_PREDEFINITO = (_progetto_della_chiave(chiave_json) if chiave_json else "") or segreto("gee_project", "")
with st.sidebar:
    st.markdown("### 🛰️ SPECTRA")
    st.caption("L'Italia vista dai satelliti")
    st.radio("Fonte dei dati", ["Dimostrativa (dati di esempio)", "Dati reali (Earth Engine)"],
             index=1 if chiave_json else 0, key="modalita",
             help="La modalità dimostrativa serve a provare l'interfaccia: i numeri sono inventati.")
    if st.session_state["modalita"].startswith("Dati reali"):
        st.session_state.setdefault("progetto", PROGETTO_PREDEFINITO)
        st.text_input("Progetto Google Cloud", key="progetto",
                      help="L'ID del progetto registrato su Earth Engine. Viene letto in automatico dalla chiave.")

errore_ee = None
if st.session_state["modalita"].startswith("Dati reali"):
    if not st.session_state.get("progetto"):
        errore_ee = "manca il nome del progetto Google Cloud"
    elif not st.session_state.get("ee_pronto"):
        errore_ee = m.inizializza_earth_engine(st.session_state["progetto"], chiave_json)
        # se il progetto scritto a mano è sbagliato, riprova con quello della chiave
        if errore_ee and PROGETTO_PREDEFINITO and st.session_state["progetto"] != PROGETTO_PREDEFINITO:
            if m.inizializza_earth_engine(PROGETTO_PREDEFINITO, chiave_json) is None:
                errore_ee = None
                st.session_state["progetto_usato"] = PROGETTO_PREDEFINITO
        st.session_state["ee_pronto"] = errore_ee is None

def _email_account(chiave) -> str:
    """Solo l'indirizzo dell'account di servizio (non è un dato segreto)."""
    try:
        info = json.loads(chiave) if isinstance(chiave, str) else dict(chiave)
        return info.get("client_email", "non trovato nella chiave")
    except Exception:  # noqa: BLE001
        return "la chiave non è un JSON valido"


with st.sidebar.expander("🔧 Collegamento e verifica dei dati reali", expanded=bool(errore_ee)):
    st.markdown(f"**Chiave nei Secrets:** {'trovata ✅' if chiave_json else 'non trovata ❌'}")
    if chiave_json:
        st.markdown(f"**Account di servizio:** `{_email_account(chiave_json)}`")
    st.markdown(f"**Progetto:** `{st.session_state.get('progetto_usato') or st.session_state.get('progetto') or PROGETTO_PREDEFINITO or '—'}`")
    if not st.session_state["modalita"].startswith("Dati reali"):
        st.info("Per collegarti scegli «Dati reali (Earth Engine)» qui sopra.")
    elif st.session_state.get("ee_pronto"):
        st.success("Earth Engine collegato ✅")
        st.caption("Prova ogni indicatore su un mese e su tutte le regioni. Richiede uno o due minuti.")
        if st.button("Avvia la verifica"):
            with st.spinner("Verifica in corso…"):
                st.session_state["verifica"] = m.verifica_indicatori()
        if "verifica" in st.session_state:
            st.dataframe(st.session_state["verifica"], hide_index=True,
                         column_order=["esito", "indicatore", "dettaglio"])
    else:
        st.error(f"Earth Engine non collegato: {errore_ee}")
        if st.button("Riprova il collegamento"):
            st.session_state.pop("ee_pronto", None)
            st.rerun()


# ---------------------------------------------------------------------------
# Pagine
# ---------------------------------------------------------------------------

def home():
    hero("SPECTRA",
         "L'Italia vista dai satelliti. Aria, acqua, fuoco, calore, neve e luci: regione per regione, "
         "comune per comune, mese per mese. Dati aperti di Copernicus (Unione europea ed ESA), NASA e NOAA.",
         ["Satellite Platform for Environmental Chemistry, Tracking and Regional Analysis",
          "un progetto Officina Scientifica"])
    numeri = st.columns(4)
    numeri[0].markdown(kpi("Temi", str(len(MODULI)), "aria, acqua, fuoco, calore, neve, luci"), unsafe_allow_html=True)
    numeri[1].markdown(kpi("Indicatori", str(len(INDICATORI)), "dai gas in atmosfera alle luci notturne"),
                       unsafe_allow_html=True)
    numeri[2].markdown(kpi("Luoghi", "7.896", "comuni italiani da cercare"), unsafe_allow_html=True)
    numeri[3].markdown(kpi("Dati", "dal 2017", "fino all'ultimo mese pubblicato"), unsafe_allow_html=True)
    st.write("")
    st.markdown("### Esplora")
    colonne = st.columns(3)
    for i, modulo in enumerate(MODULI):
        with colonne[i % 3].container(border=True):
            st.markdown(f"#### {modulo['icona']} {modulo['nome']}")
            st.markdown(modulo["descrizione"])
            st.caption(" · ".join(INDICATORI[x]["nome"] for x in modulo["indicatori"]))
            st.page_link(PAGINE[modulo["id"]], label=f"Apri {modulo['nome']}", icon="🚀")
    st.write("")
    st.markdown("### Come funziona")
    passi = st.columns(3)
    passi[0].markdown(kpi("1 · Scegli un tema", "🗺️", "Mappa dell'Italia a livelli di colore, per regioni o province"),
                      unsafe_allow_html=True)
    passi[1].markdown(kpi("2 · Muovi il tempo", "🎞️", "Animazione giorno per giorno, mese per mese o anno per anno"),
                      unsafe_allow_html=True)
    passi[2].markdown(kpi("3 · Cerca il tuo comune", "📍", "Confronta città, laghi, foreste e montagne nel tempo"),
                      unsafe_allow_html=True)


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
