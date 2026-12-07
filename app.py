"""
SPECTRA – Satellite Platform for Environmental Chemistry, Tracking and Regional Analysis
un progetto Officina Scientifica

Avvio:  streamlit run app.py
"""

import json

import streamlit as st

import motore as m
from interfaccia import applica_stile, da_telefono, griglia, hero, kpi, pagina_modulo, t, testo_modulo, nome_ind
from pagine import pagina_comune, pagina_scuola
from moduli import INDICATORI, MODULI

st.set_page_config(page_title="SPECTRA · L'Italia vista dai satelliti", page_icon="🛰️", layout="wide",
                   initial_sidebar_state="collapsed")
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
         t("L'Italia vista dai satelliti. Aria, acqua, mare, fuoco, calore, neve e città: regione per regione, comune per "
           "comune, mese per mese. Dati aperti di Copernicus (Unione europea ed ESA), NASA e NOAA."),
         ["Satellite Platform for Environmental Chemistry, Tracking and Regional Analysis",
          t("un progetto Officina Scientifica")])
    griglia([kpi(t("Temi"), str(len(MODULI)), t("aria, acqua, mare, fuoco, calore, neve, città")),
             kpi(t("Indicatori"), str(len(INDICATORI)), t("dai gas in atmosfera alle luci notturne")),
             kpi(t("Luoghi"), "7.896", t("comuni italiani da cercare")),
             kpi(t("Dati"), t("dal 2017"), t("fino all'ultimo mese pubblicato"))])

    speciali = st.columns(2)
    with speciali[0].container(border=True):
        st.markdown(f"#### 🏘️ {t('Il tuo comune')}")
        st.markdown(t("La carta d'identità ambientale di ogni comune, da condividere"))
        st.page_link(PAGINA_COMUNE, label=t("Cerca il tuo comune"), icon="🔎", use_container_width=True)
    with speciali[1].container(border=True):
        st.markdown(f"#### 🎒 {t('Per la scuola')}")
        st.markdown(t("Schede pronte per la classe: ogni storia diventa una lezione di scienze, geografia o "
                      "educazione civica, con domande guida e attività da fare con la mappa."))
        st.page_link(PAGINA_SCUOLA, label=t("Per la scuola"), icon="📚", use_container_width=True)

    st.markdown(f'<div class="spectra-sezione">{t("Esplora")}</div>', unsafe_allow_html=True)
    colonne = st.columns(3)
    for i, modulo in enumerate(MODULI):
        with colonne[i % 3].container(border=True):
            st.markdown(f"#### {modulo['icona']} {testo_modulo(modulo, 'nome')}")
            st.markdown(testo_modulo(modulo, "descrizione"))
            st.page_link(PAGINE[modulo["id"]], label=f"{t('Apri')} {testo_modulo(modulo, 'nome')}", icon="🚀",
                         use_container_width=True)
    st.markdown(f'<div class="spectra-sezione">{t("Come funziona")}</div>', unsafe_allow_html=True)
    griglia([kpi(t("1 · Scegli un tema"), "🗺️", t("Mappa dell'Italia a livelli di colore, per regioni o province")),
             kpi(t("2 · Muovi il tempo"), "🎞️", t("Animazione giorno per giorno, mese per mese o anno per anno")),
             kpi(t("3 · Cerca il tuo comune"), "📍", t("La carta d'identità ambientale di ogni comune, da condividere"))])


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
            st.caption("ℹ️ " + t("Mostro i dati già precalcolati."))
        pagina_modulo(modulo)
    mostra.__name__ = f"pagina_{modulo['id']}"
    return mostra


def _apri_area_tecnica():
    st.session_state["area_tecnica"] = True
    st.session_state["vai_area_tecnica"] = True


st.session_state.setdefault("lingua", "it")
PAGINA_HOME = st.Page(home, title=t("Home"), icon="🛰️", default=True)
PAGINE = {mod["id"]: st.Page(_pagina(mod), title=testo_modulo(mod, "nome"), icon=mod["icona"], url_path=mod["id"])
          for mod in MODULI}
PAGINA_COMUNE = st.Page(pagina_comune, title=t("Il tuo comune"), icon="🏘️", url_path="comune")
PAGINA_SCUOLA = st.Page(lambda: pagina_scuola(PAGINE), title=t("Per la scuola"), icon="🎒", url_path="scuola")
PAGINA_TECNICA = st.Page(area_tecnica, title=t("Area tecnica"), icon="⚙️", url_path="area-tecnica")

menu = {"SPECTRA": [PAGINA_HOME, PAGINA_COMUNE, PAGINA_SCUOLA], t("Esplora"): list(PAGINE.values())}
if st.session_state.get("area_tecnica"):
    menu[t("Riservato")] = [PAGINA_TECNICA]
# menu in alto: sul telefono diventa un pulsante ☰ ben visibile, invece di una barra laterale nascosta
navigazione = st.navigation(menu, position="top")

# in testa a ogni pagina: sul telefono il menu delle sezioni (il menu in alto lì viene nascosto), poi la lingua
colonna_menu, _, colonna_lingua = st.columns([1.3, 3.7, 1.3])
if da_telefono():
    with colonna_menu.popover("☰ Menu", use_container_width=True):
        st.page_link(PAGINA_HOME, label=t("Home"), icon="🛰️", use_container_width=True)
        st.page_link(PAGINA_COMUNE, label=t("Il tuo comune"), icon="🏘️", use_container_width=True)
        st.page_link(PAGINA_SCUOLA, label=t("Per la scuola"), icon="🎒", use_container_width=True)
        for mod in MODULI:
            st.page_link(PAGINE[mod["id"]], label=testo_modulo(mod, "nome"), icon=mod["icona"], use_container_width=True)
colonna_lingua.segmented_control(t("Lingua"), ["it", "en"], key="lingua", label_visibility="collapsed",
                                 format_func=lambda x: "🇮🇹 IT" if x == "it" else "🇬🇧 EN")

with st.sidebar:
    st.caption(t("Dati: Copernicus (UE/ESA/ECMWF), NASA, NOAA, Google Earth Engine. Confini: ISTAT tramite openpolis "
                 "(CC BY). Un progetto Officina Scientifica."))
    st.button("⚙️", key="btn_area_tecnica", help=t("Area tecnica"), type="tertiary", on_click=_apri_area_tecnica)

if st.session_state.pop("vai_area_tecnica", False):
    st.switch_page(PAGINA_TECNICA)

navigazione.run()

st.markdown('<div style="height:24px"></div>', unsafe_allow_html=True)
st.caption("🛰️ SPECTRA · " + t("Dati: Copernicus (UE/ESA/ECMWF), NASA, NOAA, Google Earth Engine. Confini: ISTAT tramite "
                               "openpolis (CC BY). Un progetto Officina Scientifica."))
