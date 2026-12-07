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

MODALITA = ["Dati reali (Earth Engine)", "Dimostrativa (dati di esempio)"]


def segreto(chiave: str, predefinito=None):
    """Legge un valore dai Secrets di Streamlit senza errori se non esistono."""
    try:
        return st.secrets[chiave] if chiave in st.secrets else predefinito
    except Exception:  # noqa: BLE001
        return predefinito


def _dalla_chiave(chiave, campo: str, se_errore: str = "") -> str:
    try:
        info = json.loads(chiave) if isinstance(chiave, str) else dict(chiave)
        return info.get(campo, se_errore)
    except Exception:  # noqa: BLE001
        return se_errore


# ---------------------------------------------------------------------------
# Collegamento a Earth Engine (invisibile al pubblico)
# ---------------------------------------------------------------------------

chiave_json = segreto("gee_service_account_json") or segreto("gee_service_account")
# Il progetto si prende dalla chiave; gee_project nei Secrets serve solo se la chiave non c'è
PROGETTO_PREDEFINITO = (_dalla_chiave(chiave_json, "project_id") if chiave_json else "") or segreto("gee_project", "")

st.session_state.setdefault("modalita", MODALITA[0] if chiave_json else MODALITA[1])
st.session_state.setdefault("progetto", PROGETTO_PREDEFINITO)

errore_ee = None
if st.session_state["modalita"] == MODALITA[0]:
    if not st.session_state.get("progetto"):
        errore_ee = "manca l'ID del progetto Google Cloud"
    elif not st.session_state.get("ee_pronto"):
        errore_ee = m.inizializza_earth_engine(st.session_state["progetto"], chiave_json)
        if errore_ee and PROGETTO_PREDEFINITO and st.session_state["progetto"] != PROGETTO_PREDEFINITO:
            if m.inizializza_earth_engine(PROGETTO_PREDEFINITO, chiave_json) is None:
                errore_ee = None
                st.session_state["progetto"] = PROGETTO_PREDEFINITO
        st.session_state["ee_pronto"] = errore_ee is None
        st.session_state["errore_ee"] = errore_ee
    else:
        errore_ee = None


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
    st.markdown('<div class="spectra-sezione">Esplora</div>', unsafe_allow_html=True)
    colonne = st.columns(3)
    for i, modulo in enumerate(MODULI):
        with colonne[i % 3].container(border=True):
            st.markdown(f"#### {modulo['icona']} {modulo['nome']}")
            st.markdown(modulo["descrizione"])
            st.caption(" · ".join(INDICATORI[x]["nome"] for x in modulo["indicatori"]))
            st.page_link(PAGINE[modulo["id"]], label=f"Apri {modulo['nome']}", icon="🚀")
    st.markdown('<div class="spectra-sezione">Come funziona</div>', unsafe_allow_html=True)
    passi = st.columns(3)
    passi[0].markdown(kpi("1 · Scegli un tema", "🗺️", "Mappa dell'Italia a livelli di colore, per regioni o province"),
                      unsafe_allow_html=True)
    passi[1].markdown(kpi("2 · Muovi il tempo", "🎞️", "Animazione giorno per giorno, mese per mese o anno per anno"),
                      unsafe_allow_html=True)
    passi[2].markdown(kpi("3 · Cerca il tuo comune", "📍", "Confronta città, laghi, foreste e montagne nel tempo"),
                      unsafe_allow_html=True)


def area_tecnica():
    """Pagina riservata: fonte dei dati, collegamento a Earth Engine, verifica dei dataset."""
    password = segreto("admin_password")
    if password and not st.session_state.get("admin_ok"):
        st.markdown("### ⚙️ Area tecnica")
        tentativo = st.text_input("Password", type="password")
        if tentativo:
            if tentativo == password:
                st.session_state["admin_ok"] = True
                st.rerun()
            st.error("Password sbagliata.")
        return

    st.markdown("### ⚙️ Area tecnica")
    st.caption("Questa pagina non compare nel menu pubblico. Le impostazioni valgono solo per la tua sessione.")

    c1, c2 = st.columns(2)
    with c1.container(border=True):
        st.markdown("**Fonte dei dati**")
        scelta = st.radio("Fonte dei dati", MODALITA, index=MODALITA.index(st.session_state["modalita"]),
                          label_visibility="collapsed")
        progetto = st.text_input("ID del progetto Google Cloud", value=st.session_state["progetto"],
                                 help="Viene letto in automatico dalla chiave JSON.")
        if scelta != st.session_state["modalita"] or progetto != st.session_state["progetto"]:
            st.session_state["modalita"], st.session_state["progetto"] = scelta, progetto
            st.session_state.pop("ee_pronto", None)
            st.rerun()

    with c2.container(border=True):
        st.markdown("**Collegamento a Earth Engine**")
        st.markdown(f"Chiave nei Secrets: {'trovata ✅' if chiave_json else 'non trovata ❌'}")
        if chiave_json:
            st.markdown(f"Account di servizio: `{_dalla_chiave(chiave_json, 'client_email', 'chiave non valida')}`")
        st.markdown(f"Progetto: `{st.session_state['progetto'] or '—'}`")
        if st.session_state["modalita"] != MODALITA[0]:
            st.info("Stai usando i dati dimostrativi.")
        elif st.session_state.get("ee_pronto"):
            st.success("Earth Engine collegato ✅")
        else:
            st.error(f"Earth Engine non collegato: {st.session_state.get('errore_ee') or errore_ee}")
            if st.button("Riprova il collegamento"):
                st.session_state.pop("ee_pronto", None)
                st.rerun()

    with st.container(border=True):
        st.markdown("**Verifica dei dataset**")
        st.caption("Prova ogni indicatore su un mese e su tutte le regioni. Richiede uno o due minuti.")
        if st.button("Avvia la verifica", disabled=not st.session_state.get("ee_pronto"), type="primary"):
            with st.spinner("Verifica in corso…"):
                st.session_state["verifica"] = m.verifica_indicatori()
        if "verifica" in st.session_state:
            st.dataframe(st.session_state["verifica"], hide_index=True, width="stretch",
                         column_order=["esito", "indicatore", "dettaglio"])

    with st.container(border=True):
        st.markdown("**Dati precalcolati** (cartella `dati/`)")
        file = sorted(m.CARTELLA_DATI.glob("*.csv"))
        if not file:
            st.caption("Nessun file ancora: l'app calcola tutto al momento con Earth Engine.")
        else:
            righe = []
            for f in file:
                d = m.leggi_precalcolati(*f.stem.split("__"))
                righe.append({"file": f.name, "periodi": d["inizio"].nunique(),
                              "dal": f"{d['inizio'].min():%Y-%m}", "al": f"{d['inizio'].max():%Y-%m}"})
            st.dataframe(righe, hide_index=True, width="stretch")
        if st.button("Svuota la memoria dei calcoli"):
            st.cache_data.clear()
            st.success("Memoria svuotata: i dati verranno ricalcolati o riletti dai file.")

    if st.button("← Chiudi l'area tecnica"):
        st.session_state["area_tecnica"] = False
        st.switch_page(PAGINA_HOME)


def _pagina(modulo):
    def mostra():
        if errore_ee:
            st.caption("ℹ️ Mostro i dati già precalcolati.")
        pagina_modulo(modulo)
    mostra.__name__ = f"pagina_{modulo['id']}"
    return mostra


def _apri_area_tecnica():
    st.session_state["area_tecnica"] = True
    st.session_state["vai_area_tecnica"] = True


PAGINA_HOME = st.Page(home, title="Home", icon="🛰️", default=True)
PAGINE = {mod["id"]: st.Page(_pagina(mod), title=mod["nome"], icon=mod["icona"], url_path=mod["id"]) for mod in MODULI}
PAGINA_TECNICA = st.Page(area_tecnica, title="Area tecnica", icon="⚙️", url_path="area-tecnica")

menu = {"SPECTRA": [PAGINA_HOME], "Esplora": list(PAGINE.values())}
if st.session_state.get("area_tecnica"):
    menu["Riservato"] = [PAGINA_TECNICA]
navigazione = st.navigation(menu)

with st.sidebar:
    st.caption("Dati: Copernicus (UE/ESA/ECMWF), NASA, NOAA, Google Earth Engine. "
               "Confini: ISTAT tramite openpolis (CC BY). Un progetto Officina Scientifica.")
    st.button("⚙️", key="btn_area_tecnica", help="Area tecnica", type="tertiary", on_click=_apri_area_tecnica)

if st.session_state.pop("vai_area_tecnica", False):
    st.switch_page(PAGINA_TECNICA)

navigazione.run()
