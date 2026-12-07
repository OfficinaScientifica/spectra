"""
Interfaccia di SPECTRA: stile, lingua, mappe, grafici e pagina di ogni sezione.
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import esporta
import motore as m
import traduzioni as tr
from moduli import ANNI_NORMALE, INDICATORI, STORIE

# Colori dell'interfaccia
SFONDO, PANNELLO, TESTO, TENUE = "#070B18", "#0E1630", "#E8EEF9", "#8FA3C7"
ACCENTO, ACCENTO_2, AMBRA = "#3DDCFF", "#B98CFF", "#FFC857"
GRIGLIA = "rgba(255,255,255,0.08)"

# Mappa senza cartina di sfondo (nessun servizio esterno): solo il colore del pannello
STILE_MAPPA = {"version": 8, "sources": {}, "layers": [
    {"id": "sfondo", "type": "background", "paint": {"background-color": PANNELLO}}]}
VISTA_ITALIA = dict(style=STILE_MAPPA, center=dict(lat=41.9, lon=12.5), zoom=4.6)

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap');
h1, h2, h3, h4 {{ font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -0.02em; }}
.block-container {{ padding-top: 3.2rem; max-width: 1400px; }}
[data-testid="stSidebar"] {{ background: #0A1022; }}
.spectra-hero {{
  background: radial-gradient(circle at 15% 0%, rgba(61,220,255,.22), transparent 45%),
              radial-gradient(circle at 90% 100%, rgba(185,140,255,.18), transparent 45%),
              linear-gradient(135deg, {PANNELLO} 0%, {SFONDO} 75%);
  border: 1px solid rgba(61,220,255,.25); border-radius: 18px; padding: 26px 30px; margin: 0 0 14px 0;
}}
.spectra-hero .titolo {{ font-family: 'Space Grotesk', sans-serif; font-size: 2.5rem; font-weight: 700; line-height: 1.1;
  background: linear-gradient(90deg, {ACCENTO}, {ACCENTO_2}); -webkit-background-clip: text; background-clip: text;
  color: transparent; }}
.spectra-hero .sotto {{ display: block; color: {TESTO}; font-size: 1.05rem; margin-top: 8px; max-width: 900px; }}
.spectra-hero.compatto {{ padding: 18px 24px; }}
.spectra-hero.compatto .titolo {{ font-size: 1.9rem; }}
.spectra-hero.compatto .sotto {{ font-size: .98rem; margin-top: 4px; }}
.spectra-chip {{ display: inline-block; padding: 3px 12px; border-radius: 999px; margin: 10px 8px 0 0;
  border: 1px solid rgba(61,220,255,.35); background: rgba(61,220,255,.08); color: #BFEFFF; font-size: .82rem; }}
.spectra-kpi {{ background: {PANNELLO}; border: 1px solid rgba(255,255,255,.08); border-radius: 14px;
  padding: 14px 16px; height: 100%; min-height: 112px; }}
.spectra-kpi .etichetta {{ color: {TENUE}; font-size: .74rem; text-transform: uppercase; letter-spacing: .08em; }}
.spectra-kpi .valore {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.65rem; font-weight: 700; color: {TESTO};
  line-height: 1.2; margin-top: 4px; }}
.spectra-kpi .nota {{ color: {TENUE}; font-size: .85rem; margin-top: 2px; }}
.spectra-kpi .su {{ color: #FF7A90; font-weight: 600; }}
.spectra-kpi .giu {{ color: {ACCENTO}; font-weight: 600; }}
.spectra-storia {{ border-left: 3px solid {ACCENTO}; background: rgba(61,220,255,.07); padding: 10px 14px;
  border-radius: 0 10px 10px 0; margin: 6px 0 10px 0; color: {TESTO}; }}
.spectra-sezione {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.35rem; font-weight: 700; color: {TESTO};
  margin: 22px 0 10px 0; padding-left: 10px; border-left: 3px solid {ACCENTO}; }}
.spectra-etichetta {{ color: {TENUE}; font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; margin: 2px 0 6px 0; }}
.spectra-etichetta .unita {{ text-transform: none; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-color: rgba(255,255,255,.08) !important; border-radius: 14px; }}
div[data-testid="stTabs"] button p {{ font-size: 1rem; }}
/* griglie che si adattano alla larghezza dello schermo */
.spectra-griglia {{ display: grid; gap: 12px; margin: 4px 0 14px 0; grid-template-columns: repeat(4, minmax(0, 1fr)); }}
.spectra-griglia.tre {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
@media (max-width: 900px) {{ .spectra-griglia, .spectra-griglia.tre {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .spectra-griglia.tre > :last-child {{ grid-column: 1 / -1; }} }}
.spectra-griglia .spectra-kpi {{ min-height: 0; }}
.spectra-kpi .valore {{ overflow-wrap: anywhere; }}
/* collegamenti alle pagine come pulsanti grandi, facili da toccare */
[data-testid="stPageLink"] a {{ display: flex; justify-content: center; padding: 10px 14px; border-radius: 12px;
  background: rgba(61,220,255,.10); border: 1px solid rgba(61,220,255,.35); }}
[data-testid="stPageLink"] a:hover {{ background: rgba(61,220,255,.22); }}
[data-testid="stPageLink"] a p {{ font-weight: 600; font-size: 1rem; }}
/* titoli e spazi più piccoli sugli schermi stretti */
.spectra-hero .titolo {{ font-size: clamp(1.7rem, 5vw, 2.5rem); }}
.spectra-hero.compatto .titolo {{ font-size: clamp(1.4rem, 4.2vw, 1.9rem); }}
@media (max-width: 640px) {{
  .block-container {{ padding: 3.2rem .8rem 2rem .8rem; }}
  .spectra-hero {{ padding: 16px 16px; border-radius: 14px; }}
  .spectra-hero .sotto {{ font-size: .95rem; }}
  .spectra-chip {{ font-size: .75rem; margin-top: 6px; }}
  .spectra-griglia, .spectra-griglia.tre {{ gap: 8px; }}
  .spectra-kpi {{ padding: 10px 12px; border-radius: 12px; }}
  .spectra-kpi .valore {{ font-size: 1.25rem; }}
  .spectra-kpi .etichetta {{ font-size: .66rem; }}
  .spectra-kpi .nota {{ font-size: .78rem; }}
  div[data-testid="stTabs"] button p {{ font-size: .9rem; }}
}}
</style>
"""


# ---------------------------------------------------------------------------
# Lingua
# ---------------------------------------------------------------------------

def lingua() -> str:
    valore = st.session_state.get("lingua")
    return valore if valore in ("it", "en") else "it"


def t(testo: str) -> str:
    """Traduce una frase dell'interfaccia (se la lingua è l'inglese)."""
    return tr.UI.get(testo, testo) if lingua() == "en" else testo


def nome_ind(ind_id: str) -> str:
    return tr.INDICATORI_EN[ind_id]["nome"] if lingua() == "en" else INDICATORI[ind_id]["nome"]


def spiegazione(ind_id: str) -> str:
    return tr.INDICATORI_EN[ind_id]["spiegazione"] if lingua() == "en" else INDICATORI[ind_id]["spiegazione"]


def unita(ind: dict) -> str:
    return tr.UNITA_EN.get(ind["unita"], ind["unita"]) if lingua() == "en" else ind["unita"]


def testo_modulo(modulo: dict, campo: str) -> str:
    return tr.MODULI_EN[modulo["id"]][campo] if lingua() == "en" else modulo[campo]


def testo_storia(storia: dict, campo: str) -> str:
    return tr.STORIE_EN[storia["titolo"]][campo] if lingua() == "en" else storia[campo]


def fmt_stagione(s: str) -> str:
    return tr.STAGIONI_EN.get(s, s) if lingua() == "en" else s


def fmt_passo(p: str) -> str:
    return tr.PASSI_EN.get(p, p) if lingua() == "en" else p


def fmt_livello(livello: str) -> str:
    return tr.LIVELLI_EN.get(livello, livello) if lingua() == "en" else livello


def mese(tempo: pd.Timestamp) -> str:
    return f"{tr.MESI[lingua()][tempo.month - 1]} {tempo.year}"


def fmt(x) -> str:
    """Numero con le cifre giuste e la virgola italiana (o il punto inglese)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    testo = f"{x:,.2f}" if abs(x) < 10 else f"{x:,.1f}"
    if lingua() == "en":
        return testo
    return testo.replace(",", "·").replace(".", ",").replace("·", ".")


# ---------------------------------------------------------------------------
# Elementi grafici
# ---------------------------------------------------------------------------

def applica_stile() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(titolo: str, sottotitolo: str, chips: list[str], icona: str = "", compatto: bool = False) -> None:
    chip_html = "".join(f'<span class="spectra-chip">{c}</span>' for c in chips)
    icona_html = f'<span style="font-size:{1.7 if compatto else 2.2}rem;margin-right:10px">{icona}</span>' if icona else ""
    classe = "spectra-hero compatto" if compatto else "spectra-hero"
    st.markdown(f'<div class="{classe}">{icona_html}<span class="titolo">{titolo}</span>'
                f'<div class="sotto">{sottotitolo}</div>{chip_html}</div>', unsafe_allow_html=True)


def da_telefono() -> bool:
    """Riconosce telefoni e tablet dal browser, per regolare zoom e altezza delle mappe."""
    try:
        agente = st.context.headers.get("user-agent", "")
    except Exception:  # noqa: BLE001
        return False
    return any(k in agente for k in ("Mobi", "Android", "iPhone", "iPad"))


# Grafici: niente barra degli strumenti e niente zoom con la rotella o con le dita,
# così sul telefono la pagina scorre normalmente anche passando sopra la mappa
CONFIG_GRAFICI = {"displayModeBar": False, "scrollZoom": False, "doubleClick": False}


def griglia(riquadri: list[str]) -> None:
    """Riquadri affiancati che si dispongono da soli: 3 o 4 per riga sul computer, 2 su tablet e telefono."""
    classe = "spectra-griglia tre" if len(riquadri) == 3 else "spectra-griglia"
    st.markdown(f'<div class="{classe}">{"".join(riquadri)}</div>', unsafe_allow_html=True)


def kpi(etichetta: str, valore: str, nota: str = "") -> str:
    return (f'<div class="spectra-kpi"><div class="etichetta">{etichetta}</div>'
            f'<div class="valore">{valore}</div><div class="nota">{nota}</div></div>')


def etichetta(testo: str, unita_html: str = "") -> None:
    extra = f' · <span class="unita">{unita_html}</span>' if unita_html else ""
    st.markdown(f'<div class="spectra-etichetta">{testo}{extra}</div>', unsafe_allow_html=True)


def variazione_html(diff: float, tipo: str, unita_txt: str) -> str:
    if diff is None or (isinstance(diff, float) and math.isnan(diff)):
        return "—"
    classe = "su" if diff > 0 else "giu"
    freccia = "▲" if diff > 0 else "▼"
    breve = unita_txt if len(unita_txt) <= 6 else ""  # unità lunghe (es. "indice da −1 a 1") non stanno nel riquadro
    quantita = f"{fmt(abs(diff))}%" if tipo == "%" else f"{fmt(abs(diff))} {breve}".strip()
    return f'<span class="{classe}">{freccia} {quantita}</span>'


# ---------------------------------------------------------------------------
# Dati: dimostrativi, precalcolati o calcolati al momento
# ---------------------------------------------------------------------------

def reale() -> bool:
    return st.session_state.get("modalita", "").startswith("Dati reali")


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def _calcola_gee(ind_id: str, bersaglio: str, luoghi: tuple, inizi: tuple, unita_ee: str, quantita: int,
                 progetto: str) -> pd.DataFrame:
    diz = {nome: (lat, lon, r) for nome, lat, lon, r in luoghi}
    return m.calcola_gee(ind_id, m.bersagli(bersaglio, diz), list(inizi), unita_ee, quantita)


@st.cache_data(show_spinner=False)
def _precalcolati(ind_id: str, bersaglio: str):
    return m.leggi_precalcolati(ind_id, bersaglio)


def ottieni(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], passo: str, luoghi: dict | None = None) -> pd.DataFrame:
    """Come _ottieni, ma con colonne sempre dello stesso tipo: date vere in «inizio», numeri in «valore».
    (Unendo file precalcolati e calcoli nuovi le date possono arrivare come testo o miste.)"""
    dati = _ottieni(ind_id, bersaglio, inizi, passo, luoghi)
    if not dati.empty:
        dati = dati.assign(inizio=pd.to_datetime(dati["inizio"]), valore=pd.to_numeric(dati["valore"], errors="coerce"))
    return dati


def _ottieni(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], passo: str, luoghi: dict | None = None) -> pd.DataFrame:
    """Valori per ogni area (o luogo) e periodo. Dimostrativa: inventati.
    Reale: prima i file precalcolati, poi Earth Engine per ciò che manca, un anno alla volta."""
    vuoto = pd.DataFrame(columns=["nome", "inizio", "valore"])
    luoghi = luoghi or {}
    inizi = m.disponibili(ind_id, sorted(set(inizi)))
    if not inizi or (bersaglio == "luoghi" and not luoghi):
        return vuoto
    if not reale():
        return m.demo(ind_id, m.bersagli(bersaglio, luoghi), inizi, passo)

    unita_ee, quantita, _ = m.PASSI[passo]
    if INDICATORI[ind_id]["base"] == "year":
        unita_ee, quantita = "year", 1
    elif passo not in m.PASSI_BREVI:
        unita_ee, quantita = "month", 1

    nomi = set(luoghi) if bersaglio == "luoghi" else {a["nome"] for a in m.bersagli(bersaglio)}
    trovati, mancanti = vuoto, list(inizi)
    if passo not in m.PASSI_BREVI:
        file = _precalcolati(ind_id, bersaglio)
        if file is not None:
            trovati = file[file["inizio"].isin(inizi) & file["nome"].isin(nomi)]
            completi = trovati.groupby("inizio")["nome"].nunique()
            # per le aree basta metà (alcune possono non avere dati, es. per le nuvole); per i luoghi servono tutti
            soglia = len(nomi) if bersaglio == "luoghi" else max(1, len(nomi) // 2)
            presenti = set(completi[completi >= soglia].index)
            trovati = trovati[trovati["inizio"].isin(presenti)]
            mancanti = [x for x in inizi if x not in presenti]
    if not mancanti:
        return trovati
    if not st.session_state.get("ee_pronto"):
        if trovati.empty:
            raise RuntimeError("questo periodo non è nei dati precalcolati e Earth Engine non è collegato")
        st.caption(f"{t('Mostro solo i periodi già precalcolati: ne mancano')} {len(mancanti)} {t('su')} {len(inizi)}.")
        return trovati

    gruppi: dict = {}
    for x in mancanti:  # un gruppo per anno (per mese con i passi giornalieri): ogni gruppo resta in memoria
        gruppi.setdefault((x.year, x.month if unita_ee == "day" else 0), []).append(x)
    luoghi_t = tuple(sorted((k, *v) for k, v in luoghi.items()))
    barra = st.progress(0.0, text=t("Calcolo sui server di Earth Engine…")) if len(gruppi) > 1 else None
    pezzi = [trovati]
    for n, gruppo in enumerate(gruppi.values()):
        pezzi.append(_calcola_gee(ind_id, bersaglio, luoghi_t, tuple(x.strftime("%Y-%m-%d") for x in gruppo),
                                  unita_ee, quantita, st.session_state.get("progetto", "")))
        if barra:
            barra.progress((n + 1) / len(gruppi), text=f"{t('Calcolo sui server di Earth Engine…')} {n + 1}/{len(gruppi)}")
    if barra:
        barra.empty()
    return pd.concat(pezzi, ignore_index=True)


def valori_aggregati(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], luoghi: dict | None = None) -> pd.Series:
    """Un valore per area: il periodo aggregato (media o somma dei mesi)."""
    ind = INDICATORI[ind_id]
    passo = "Anno per anno" if ind["base"] == "year" else "Mese per mese"
    dati = ottieni(ind_id, bersaglio, inizi, passo, luoghi)
    if dati.empty:
        return pd.Series(dtype=float)
    return dati.groupby("nome")["valore"].agg(lambda s: m.aggrega(s, ind["modo"]))


def normali(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], luoghi: dict | None = None) -> pd.Series:
    """Il valore normale dello stesso periodo negli anni di riferimento (2019–2023)."""
    ind = INDICATORI[ind_id]
    periodi = m.periodi_normale(ind_id, inizi)
    tutti = [x for v in periodi.values() for x in v]
    passo = "Anno per anno" if ind["base"] == "year" else "Mese per mese"
    dati = ottieni(ind_id, bersaglio, tutti, passo, luoghi)
    return m.normale(dati, periodi, ind["modo"])


@st.cache_data(show_spinner=False)
def comuni() -> dict:
    """Tutti i comuni italiani: 'Nome (PR)' -> (lat, lon, regione). Vuoto se il file manca."""
    cartella = Path(__file__).parent
    # di solito sta in confini/, ma va bene anche nella cartella principale
    percorso = next((p for p in (cartella / "confini" / "comuni.csv", cartella / "comuni.csv") if p.exists()), None)
    if percorso is None:
        return {}
    d = pd.read_csv(percorso, keep_default_na=False)
    return {f"{r.nome} ({r.provincia})": (r.lat, r.lon, r.regione) for r in d.itertuples()}


MESSAGGIO_COMUNI = ("Manca l'elenco dei comuni: carica il file comuni.csv nella cartella «confini» del repository "
                    "GitHub (Add file → Upload files), poi riavvia l'app.")


# ---------------------------------------------------------------------------
# Colori, mappe e grafici
# ---------------------------------------------------------------------------

def _esadecimale(colore: str) -> str:
    if colore.startswith("#"):
        return colore
    numeri = colore[colore.index("(") + 1:colore.index(")")].split(",")
    return "#%02x%02x%02x" % tuple(int(round(float(x))) for x in numeri[:3])


def colori_classi(nome_palette: str, classi: int) -> list[str]:
    divergente = hasattr(px.colors.diverging, nome_palette) and not hasattr(px.colors.sequential, nome_palette)
    base = getattr(px.colors.sequential, nome_palette, None) or getattr(px.colors.diverging, nome_palette, None) \
        or px.colors.sequential.YlOrRd
    inizio = 0.0 if divergente else 0.08
    posizioni = [min(1.0, inizio + (1 - inizio) * i / max(classi - 1, 1)) for i in range(classi)]
    return [_esadecimale(c) for c in px.colors.sample_colorscale(base, posizioni)]


def scala_a_livelli(nome_palette: str, classi: int) -> list:
    scala = []
    for i, colore in enumerate(colori_classi(nome_palette, classi)):
        scala += [[i / classi, colore], [(i + 1) / classi, colore]]
    return scala


def _livelli(valori: pd.Series, limiti: list[float]) -> np.ndarray:
    classi = len(limiti) - 1
    livelli = np.clip(np.digitize(valori, limiti[1:-1]), 0, classi - 1).astype(float)
    livelli[valori.isna().to_numpy()] = np.nan
    return livelli


def _strato(confini: dict, nomi: list, valori: pd.Series, palette: str, unita_txt: str, limiti: list[float], **colorbar):
    classi = len(limiti) - 1
    return go.Choroplethmap(
        geojson=confini, locations=nomi, featureidkey="properties.nome",
        z=_livelli(valori, limiti), zmin=-0.5, zmax=classi - 0.5, colorscale=scala_a_livelli(palette, classi),
        customdata=valori.to_numpy(), marker_line_width=0.6, marker_line_color=SFONDO, marker_opacity=0.95,
        colorbar=dict(title=dict(text=unita_txt, font=dict(color=TESTO)), tickvals=[i - 0.5 for i in range(classi + 1)],
                      ticktext=[fmt(x) for x in limiti], tickfont=dict(color=TESTO), outlinewidth=0, thickness=16,
                      **colorbar),
        hovertemplate="<b>%{location}</b><br>%{customdata:,.2f} " + unita_txt + "<extra></extra>",
    )


def _layout_scuro(figura: go.Figure, altezza: int) -> None:
    vista = dict(VISTA_ITALIA, zoom=4.0 if da_telefono() else 4.75)
    figura.update_layout(map=vista, height=altezza, paper_bgcolor=PANNELLO, plot_bgcolor=PANNELLO, dragmode=False,
                         font=dict(color=TESTO, size=13), margin=dict(l=0, r=0, t=0, b=0),
                         hoverlabel=dict(bgcolor=SFONDO, font_color=TESTO, bordercolor=ACCENTO))


def _terraferma() -> go.Choroplethmap:
    """L'Italia in grigio, disegnata sopra le zone di mare: fa da riferimento e copre le sovrapposizioni con la costa."""
    regioni = m.carica_confini("Regioni")
    nomi = [f["properties"]["nome"] for f in regioni["features"]]
    return go.Choroplethmap(geojson=regioni, locations=nomi, featureidkey="properties.nome", z=[0] * len(nomi),
                            colorscale=[[0, "#1C2747"], [1, "#1C2747"]], showscale=False, hoverinfo="skip",
                            marker_line_width=0.4, marker_line_color=PANNELLO)


def figura_statica(confini: dict, valori: pd.Series, palette: str, unita_txt: str, limiti: list[float],
                   mare: bool = False) -> go.Figure:
    nomi = [f["properties"]["nome"] for f in confini["features"]]
    figura = go.Figure(data=[_strato(confini, nomi, valori.reindex(nomi), palette, unita_txt, limiti, len=0.75)])
    if mare:
        figura.add_trace(_terraferma())
    _layout_scuro(figura, 480 if da_telefono() else 620)
    return figura


def figura_classifica(valori: pd.Series, palette: str, limiti: list[float], quanti: int = 10) -> go.Figure:
    ordinati = valori.dropna().sort_values(ascending=False).head(quanti).iloc[::-1]
    colori = colori_classi(palette, len(limiti) - 1)
    classe = _livelli(ordinati.reset_index(drop=True), limiti).astype(int)
    figura = go.Figure(go.Bar(
        x=ordinati.values, y=ordinati.index, orientation="h", marker_color=[colori[c] for c in classe],
        text=[fmt(v) for v in ordinati.values], textposition="outside", textfont=dict(color=TESTO),
        hovertemplate="%{y}: %{x:,.2f}<extra></extra>", cliponaxis=False))
    basso, alto = min(0.0, float(ordinati.min())), max(0.0, float(ordinati.max()))
    margine = (alto - basso) * 0.28 or 1.0  # spazio per le etichette, anche con valori negativi
    figura.update_layout(height=34 * len(ordinati) + 30, paper_bgcolor=PANNELLO, plot_bgcolor=PANNELLO,
                         font=dict(color=TESTO, size=12), margin=dict(l=10, r=20, t=10, b=10), dragmode=False,
                         xaxis=dict(visible=False, range=[basso - (margine if basso < 0 else 0), alto + (margine if alto > 0 else 0)]),
                         yaxis=dict(tickfont=dict(color=TESTO), automargin=True))
    return figura


def figura_animata(confini: dict, fotogrammi: pd.DataFrame, palette: str, unita_txt: str, limiti: list[float],
                   durata_ms: int, mare: bool = False) -> go.Figure:
    """Mappa animata: cursore, pulsante ▶, periodo in grande e, sotto, la media di tutte le aree
    con un punto che avanza. La scala dei colori è la stessa per tutti i fotogrammi."""
    nomi = [f["properties"]["nome"] for f in confini["features"]]
    tabella = fotogrammi.pivot_table(index="nome", columns="etichetta", values="valore").reindex(nomi)
    ordine = fotogrammi.drop_duplicates("etichetta").sort_values("inizio")[["etichetta", "inizio"]]
    etichette, giorni = ordine["etichetta"].tolist(), ordine["inizio"].tolist()
    media = tabella.mean()[etichette]
    ogni = max(1, math.ceil(len(etichette) / 6))
    lungo = (giorni[-1] - giorni[0]).days > 120
    annuale = len(giorni) > 1 and (giorni[1] - giorni[0]).days > 300

    def corta(d):
        if annuale:
            return str(d.year)
        return mese(d) if lungo else f"{d.day} {tr.MESI[lingua()][d.month - 1]}"

    def titolo(e):  # i fotogrammi sostituiscono tutte le annotazioni: la didascalia va qui
        return [
            dict(text=f"<b>{e}</b>", x=0.01, y=0.995, xref="paper", yref="paper", xanchor="left", yanchor="top",
                 showarrow=False, font=dict(size=26, color=ACCENTO, family="Space Grotesk, sans-serif"),
                 bgcolor="rgba(7,11,24,0.75)", borderpad=8),
            dict(text=t("Media delle aree"), x=0, y=0.215, xref="paper", yref="paper", xanchor="left",
                 showarrow=False, font=dict(size=12, color=TENUE)),
        ]

    figura = make_subplots(rows=2, cols=1, row_heights=[0.8, 0.2], vertical_spacing=0.06,
                           specs=[[{"type": "map"}], [{"type": "xy"}]])
    figura.add_trace(_strato(confini, nomi, tabella[etichette[0]], palette, unita_txt, limiti, len=0.62, y=0.62),
                     row=1, col=1)
    figura.add_trace(go.Scatter(x=giorni, y=media.values, mode="lines", line=dict(color=TENUE, width=2),
                                hovertemplate="%{y:,.2f}<extra></extra>"), row=2, col=1)
    figura.add_trace(go.Scatter(x=[giorni[0]], y=[media.iloc[0]], mode="markers",
                                marker=dict(size=14, color=ACCENTO, line=dict(color=SFONDO, width=2)),
                                hoverinfo="skip"), row=2, col=1)
    if mare:  # aggiunta per ultima: i fotogrammi aggiornano solo le tracce 0 e 2
        figura.add_trace(_terraferma(), row=1, col=1)
    figura.frames = [
        go.Frame(name=e, traces=[0, 2], layout=dict(annotations=titolo(e)),
                 data=[go.Choroplethmap(z=_livelli(tabella[e], limiti), customdata=tabella[e].to_numpy()),
                       go.Scatter(x=[d], y=[media[e]])])
        for e, d in zip(etichette, giorni)
    ]
    avvia, pausa = ("▶ Play", "⏸ Pause") if lingua() == "en" else ("▶ Avvia", "⏸ Pausa")
    _layout_scuro(figura, 700 if da_telefono() else 880)
    figura.update_layout(
        showlegend=False, annotations=titolo(etichette[0]), margin=dict(l=70, r=10, t=10, b=120),
        updatemenus=[dict(
            type="buttons", direction="left", x=0.0, y=-0.05, xanchor="left", yanchor="top", showactive=False,
            bgcolor=SFONDO, bordercolor=ACCENTO, font=dict(color=ACCENTO, size=14),
            buttons=[dict(label=avvia, method="animate",
                          args=[None, {"frame": {"duration": durata_ms, "redraw": True}, "fromcurrent": True,
                                       "transition": {"duration": 0}}]),
                     dict(label=pausa, method="animate",
                          args=[[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}])],
        )],
        sliders=[dict(
            active=0, x=0.24, len=0.76, y=-0.04, yanchor="top", pad=dict(t=0, b=0),
            bgcolor="#1C2747", activebgcolor=ACCENTO, bordercolor=GRIGLIA,
            font=dict(color=TESTO, size=11), tickcolor=TENUE, currentvalue=dict(visible=False),
            steps=[dict(label=corta(d) if i % ogni == 0 else "", method="animate",
                        args=[[e], {"frame": {"duration": 0, "redraw": True}, "mode": "immediate"}])
                   for i, (e, d) in enumerate(zip(etichette, giorni))],
        )],
    )
    tacche = giorni[::ogni]
    figura.update_yaxes(title_text=unita_txt, row=2, col=1, gridcolor=GRIGLIA, color=TESTO, zeroline=False)
    figura.update_xaxes(row=2, col=1, gridcolor=GRIGLIA, color=TESTO, tickvals=tacche, ticktext=[corta(d) for d in tacche])
    return figura


COLORI_LINEE = [ACCENTO, ACCENTO_2, AMBRA, "#5BE3A3", "#FF7A90", "#7AA2FF", "#F4A261", "#E9F5FF"]


def figura_linee(serie: pd.DataFrame, unita_txt: str, altezza: int = 460, legenda: bool = True) -> go.Figure:
    figura = go.Figure()
    for i, (nome, d) in enumerate(serie.sort_values("inizio").groupby("nome", sort=False)):
        figura.add_trace(go.Scatter(x=d["inizio"], y=d["valore"], name=nome, mode="lines+markers",
                                    line=dict(color=COLORI_LINEE[i % len(COLORI_LINEE)], width=2.5), marker=dict(size=5),
                                    hovertemplate=f"<b>{nome}</b><br>%{{x|%m/%Y}}: %{{y:,.2f}} {unita_txt}<extra></extra>"))
    figura.update_layout(height=altezza, paper_bgcolor=PANNELLO, plot_bgcolor=PANNELLO, font=dict(color=TESTO),
                         margin=dict(l=10 if legenda else 34, r=10, t=40 if legenda else 10, b=10), hovermode="x unified",
                         dragmode=False,
                         showlegend=legenda, legend=dict(orientation="h", y=1.12, font=dict(color=TESTO)),
                         yaxis=dict(title=unita_txt if legenda else None, gridcolor=GRIGLIA, zeroline=False, automargin=True),
                         xaxis=dict(gridcolor=GRIGLIA, tickformat="%m/%Y"))
    return figura


COLORI_ANNI = ["#7AA2FF", "#5BE3A3", "#B98CFF", "#F4A261", "#FF7A90", "#E9F5FF", "#9AD1D4", "#C3B1E1"]


def figura_anni(serie: pd.DataFrame, unita_txt: str, normale: pd.Series | None = None, altezza: int = 460) -> go.Figure:
    """Un luogo, un anno per linea, mesi sull'asse orizzontale: si vede subito quale anno è stato diverso.
    L'anno più recente è in evidenza; il normale 2019–2023 (se c'è) è tratteggiato."""
    mesi_txt = tr.MESI[lingua()]
    date = pd.to_datetime(serie["inizio"])
    d = serie.assign(anno=date.dt.year, m=date.dt.month).dropna(subset=["valore"])
    anni_l = sorted(d["anno"].unique())
    figura = go.Figure()
    if normale is not None and not normale.dropna().empty:
        figura.add_trace(go.Scatter(x=[mesi_txt[i - 1] for i in normale.index], y=normale.values,
                                    name=f"{t('Normale')} {m.ANNI_NORMALE[0]}–{m.ANNI_NORMALE[1]}", mode="lines",
                                    line=dict(color=TENUE, width=2, dash="dash"),
                                    hovertemplate=f"{t('Normale')}: %{{y:,.2f}} {unita_txt}<extra></extra>"))
    for i, anno in enumerate(anni_l):
        da = d[d["anno"] == anno].sort_values("m")
        ultimo = anno == anni_l[-1]
        colore = ACCENTO if ultimo else COLORI_ANNI[(len(anni_l) - 2 - i) % len(COLORI_ANNI)]
        figura.add_trace(go.Scatter(x=[mesi_txt[k - 1] for k in da["m"]], y=da["valore"], name=str(anno),
                                    mode="lines+markers", opacity=1 if ultimo else 0.8,
                                    line=dict(color=colore, width=4 if ultimo else 2), marker=dict(size=7 if ultimo else 4),
                                    hovertemplate=f"<b>{anno}</b>: %{{y:,.2f}} {unita_txt}<extra></extra>"))
    figura.update_layout(height=altezza, paper_bgcolor=PANNELLO, plot_bgcolor=PANNELLO, font=dict(color=TESTO),
                         margin=dict(l=10, r=10, t=10, b=10), hovermode="x unified", dragmode=False,
                         legend=dict(orientation="h", x=0, y=-0.1, yanchor="top", font=dict(color=TESTO)),
                         yaxis=dict(title=unita_txt, gridcolor=GRIGLIA, zeroline=False, automargin=True),
                         xaxis=dict(gridcolor=GRIGLIA, type="category", categoryorder="array", categoryarray=mesi_txt,
                                    automargin=True))
    return figura


# ---------------------------------------------------------------------------
# Pagina di una sezione
# ---------------------------------------------------------------------------

def applica_storia(mod_id: str, storia: dict) -> None:
    ind_id = storia["indicatore"]
    chiave = f"{mod_id}_{ind_id}"
    st.session_state[f"ind_{mod_id}"] = ind_id
    st.session_state[f"anno_{chiave}"] = storia["anno"]
    if INDICATORI[ind_id]["base"] != "year":
        st.session_state[f"st_{chiave}"] = storia["stagione"]
    st.session_state[f"storia_{mod_id}"] = storia["titolo"]


def _numeri_chiave(ind_id: str, ind: dict, livello: str) -> None:
    """Media dell'ultimo periodo, confronto con il normale, area più alta e più bassa."""
    ultimo = m.ultimo_completo(ind_id)
    annuale = ind["base"] == "year"
    try:
        ora = valori_aggregati(ind_id, livello, [ultimo])
        norm = normali(ind_id, livello, [ultimo])
    except Exception:  # noqa: BLE001
        return
    if ora.dropna().empty:
        return
    u = unita(ind)
    quando = str(ultimo.year) if annuale else mese(ultimo)
    media_ora = ora.mean()
    norm_media = norm.reindex(ora.index).mean() if not norm.empty else float("nan")
    if ind["anomalia"] == "%" and norm_media and not math.isnan(norm_media):
        diff = (media_ora / norm_media - 1) * 100
    else:
        diff = media_ora - norm_media
    alta, bassa = ora.idxmax(), ora.idxmin()
    griglia([
        kpi(f"{t('Media delle aree')} · {quando}", fmt(media_ora), u),
        kpi(t("Rispetto al normale"), variazione_html(diff, ind["anomalia"], u),
            t("media 2019–2023 dello stesso mese") if not math.isnan(norm_media)
            else t("nessun dato del periodo di riferimento")),
        kpi(t("Valore più alto"), alta, f"{fmt(ora[alta])} {u}"),
        kpi(t("Valore più basso"), bassa, f"{fmt(ora[bassa])} {u}"),
    ])


def _scegli_periodo_animazione(ind_id: str, passo: str, chiave: str):
    a0, a1 = m.anni(ind_id)
    limiti_passo = {"Giorno per giorno": 92, "Settimana per settimana": 730}
    if passo in limiti_passo:
        oggi = date.today()
        predefinito = {"Giorno per giorno": (oggi - timedelta(days=60), oggi - timedelta(days=2)),
                       "Settimana per settimana": (oggi - timedelta(days=365), oggi - timedelta(days=2))}[passo]
        scelta = st.date_input(t("Dal … al …"), value=predefinito, min_value=date(2018, 7, 1), max_value=oggi,
                               format="DD/MM/YYYY", key=f"date_{chiave}_{passo}")
        if not isinstance(scelta, (list, tuple)) or len(scelta) != 2:
            st.info(t("Scegli la data di inizio e quella di fine."))
            return None
        inizio, fine = pd.Timestamp(scelta[0]), pd.Timestamp(scelta[1])
        if (fine - inizio).days > limiti_passo[passo]:
            fine = inizio + pd.Timedelta(days=limiti_passo[passo])
        return inizio, fine
    predefinito = (max(a0, a1 - 1), a1) if passo != "Anno per anno" else (a0, a1)
    anni = st.slider(t("Anni da animare"), a0, a1, predefinito, key=f"anni_{chiave}_{passo}")
    return pd.Timestamp(anni[0], 1, 1), pd.Timestamp(anni[1], 12, 31)


def pagina_modulo(modulo: dict) -> None:
    mod_id = modulo["id"]
    ids = modulo["indicatori"]
    st.session_state.setdefault(f"ind_{mod_id}", ids[0])

    hero(testo_modulo(modulo, "titolo"), testo_modulo(modulo, "descrizione"),
         [f"{len(ids)} {t('indicatori')}", t("regioni · province · comuni"), t("dati satellitari aperti")]
         + ([] if reale() else [t("⚠️ dati dimostrativi")]), icona=modulo["icona"], compatto=True)

    pannello = st.container(border=True)
    with pannello:
        if len(ids) > 1:
            etichetta(t("Che cosa vuoi vedere"))
            ind_id = st.segmented_control("Indicatore", ids, key=f"ind_{mod_id}", format_func=nome_ind,
                                          label_visibility="collapsed") or ids[0]
        else:
            ind_id = ids[0]
    ind = INDICATORI[ind_id]
    chiave = f"{mod_id}_{ind_id}"
    a0, a1 = m.anni(ind_id)
    annuale = ind["base"] == "year"
    u = unita(ind)

    storie = STORIE.get(mod_id, [])
    if storie:
        with pannello:
            etichetta(t("📖 Storie da esplorare · un clic e la mappa va al punto giusto"))
            titoli = {storia["titolo"]: storia for storia in storie}

            def _scegli_storia():
                scelta = st.session_state.get(f"pill_{mod_id}")
                if scelta:
                    applica_storia(mod_id, titoli[scelta])

            st.pills("Storie", list(titoli), key=f"pill_{mod_id}", label_visibility="collapsed",
                     format_func=lambda x: "📖 " + testo_storia(titoli[x], "titolo"), on_change=_scegli_storia)
            attiva = st.session_state.get(f"storia_{mod_id}")
            storia = next((x for x in storie if x["titolo"] == attiva and x["indicatore"] == ind_id), None)
            if storia:
                st.markdown(f'<div class="spectra-storia"><b>{testo_storia(storia, "titolo")}.</b> '
                            f'{testo_storia(storia, "testo")}</div>', unsafe_allow_html=True)

    livelli = ind["livelli"]
    _numeri_chiave(ind_id, ind, livelli[0])

    scheda_mappa, scheda_anim, scheda_luoghi, scheda_condividi, scheda_scienza = st.tabs(
        [t("🗺️ Mappa"), t("🎞️ Animazione"), t("📍 Città e luoghi"), t("📤 Condividi"), t("🔬 La scienza")])

    # ------------------------------------------------------------- mappa
    mappa_corrente = None
    with scheda_mappa:
        st.session_state.setdefault(f"anno_{chiave}", a1)
        st.session_state.setdefault(f"st_{chiave}", "Tutto l'anno")
        c1, c2, c3 = st.columns([1, 1, 1.2], vertical_alignment="bottom")
        livello = c1.segmented_control(t("Suddivisione"), livelli, default=livelli[0], key=f"liv_{chiave}",
                                       format_func=fmt_livello) or livelli[0]
        anno = c2.selectbox(t("Anno"), list(range(a1, a0 - 1, -1)), key=f"anno_{chiave}")
        stagione = "Tutto l'anno" if annuale else c3.selectbox(t("Periodo"), list(m.STAGIONI), key=f"st_{chiave}",
                                                                format_func=fmt_stagione)
        c4, c5 = st.columns([3, 1], vertical_alignment="bottom")
        vista = c4.segmented_control(t("Mostra"), ["Valori", "Differenza dal normale"], default="Valori",
                                     key=f"vista_{chiave}", format_func=t) or "Valori"
        with c5.popover(t("🎨 Colori"), use_container_width=True):
            metodo = st.radio(t("Come dividere i colori"), ["Quantili", "Intervalli uguali"], key=f"met_{chiave}",
                              format_func=t)
            classi = st.slider(t("Numero di livelli di colore"), 3, 9, 6, key=f"cl_{chiave}")

        inizi = [pd.Timestamp(anno, 1, 1)] if annuale else m.mesi_del_periodo(anno, stagione)
        try:
            with st.spinner(t("Calcolo in corso…")):
                valori = valori_aggregati(ind_id, livello, inizi)
                if vista != "Valori" and not valori.empty:
                    valori = m.anomalia(valori, normali(ind_id, livello, inizi), ind["anomalia"])
        except Exception as e:  # noqa: BLE001
            st.error(f"{t('Errore nel calcolo')}: {e}")
            valori = pd.Series(dtype=float)

        if valori.dropna().empty:
            st.warning(t("Nessun dato per questa scelta: prova un altro periodo."))
        else:
            if vista == "Valori":
                palette, unita_vista = ind["palette"], u
                limiti = m.soglie_colori(valori, metodo, classi)
                titolo_classifica = t("I 10 valori più alti")
            else:
                palette = ind["palette_anomalia"]
                unita_vista = "%" if ind["anomalia"] == "%" else u
                unita_vista = f"{unita_vista} {t('sul normale')}"
                limiti = m.soglie_simmetriche(valori, classi)
                titolo_classifica = t("I più sopra il normale")
            confini = m.carica_confini(livello)
            st.plotly_chart(figura_statica(confini, valori, palette, unita_vista, limiti, mare=livello == "Mari"),
                            width="stretch", theme=None, config=CONFIG_GRAFICI)
            col_classifica, col_dati = st.columns([3, 1])
            with col_classifica:
                etichetta(titolo_classifica, unita_vista)
                st.plotly_chart(figura_classifica(valori, palette, limiti), width="stretch", theme=None,
                                config=CONFIG_GRAFICI)
            with col_dati:
                st.download_button(t("⬇️ Scarica i dati (CSV)"),
                                   valori.dropna().sort_values(ascending=False).round(4).rename("valore")
                                   .to_csv(index_label="nome").encode("utf-8"),
                                   file_name=f"spectra_{ind_id}_{livello.lower()}_{anno}.csv", mime="text/csv",
                                   key=f"csv_{chiave}", use_container_width=True)
            periodo = str(anno) if stagione == "Tutto l'anno" else f"{fmt_stagione(stagione).split(' (')[0].lower()} {anno}"
            somma = f" ({t('somma dei mesi')})" if ind["modo"] == "somma" and not annuale and vista == "Valori" else ""
            nota_normale = f" {t('Normale = media dello stesso periodo negli anni')} {ANNI_NORMALE[0]}–{ANNI_NORMALE[1]}." \
                if vista != "Valori" else ""
            aiuto = t("Passa il mouse su un'area per leggere il valore; le aree senza colore non hanno dati.")
            st.caption(f"{nome_ind(ind_id)} · {periodo}{somma}. {aiuto}{nota_normale} {t('Fonte')}: {ind['fonte']}.")
            ultimo = m.ultimo_periodo(ind_id)
            if not annuale and max(inizi) >= ultimo:
                st.caption(f"{t('⏳ Periodo non ancora completo: i dati arrivano fino a')} {mese(ultimo)}"
                           f"{' (' + t('mese in corso compreso') + ')' if ind.get('ritardo', 1) == 0 else ''}.")
            mappa_corrente = dict(confini=confini, valori=valori, palette=palette, unita=unita_vista, limiti=limiti,
                                  periodo=periodo, livello=livello, vista=vista)

    # ------------------------------------------------------------- animazione
    animazione_corrente = None
    with scheda_anim:
        st.caption(t("Guarda come cambiano i colori nel tempo. Premi ▶ Avvia o trascina il cursore: il periodo in "
                     "alto e il punto sul grafico mostrano dove sei. La scala dei colori resta la stessa."))
        passi = ind["passi"]
        a, b = st.columns([1, 2])
        predefinito = "Mese per mese" if "Mese per mese" in passi else passi[0]
        passo = a.selectbox(t("Passo"), passi, index=passi.index(predefinito), key=f"passo_{chiave}", format_func=fmt_passo)
        livello_a = a.segmented_control(t("Suddivisione"), livelli, default=livelli[0], key=f"liva_{chiave}",
                                        format_func=fmt_livello) or livelli[0]
        with b:
            periodo_anim = _scegli_periodo_animazione(ind_id, passo, chiave)
        if passo == "Giorno per giorno":
            st.caption(t("Un singolo giorno ha molti buchi: con nuvole o neve il satellite non misura."))
        if periodo_anim is not None:
            inizi_anim = m.disponibili(ind_id, m.inizi_periodi(*periodo_anim, passo, ind["base"]))
            pronto = True
            if reale() and len(inizi_anim) > 24:
                firma = (ind_id, livello_a, passo, periodo_anim)
                if st.button(t("▶ Prepara l'animazione"), key=f"prep_{chiave}", type="primary"):
                    st.session_state[f"anim_ok_{chiave}"] = firma
                pronto = st.session_state.get(f"anim_ok_{chiave}") == firma
            if pronto:
                try:
                    dati_anim = ottieni(ind_id, livello_a, inizi_anim, passo)
                except Exception as e:  # noqa: BLE001
                    st.error(f"{t('Errore nel calcolo')}: {e}")
                    dati_anim = pd.DataFrame()
                if dati_anim.empty:
                    st.warning(t("Nessun dato per l'animazione in questo periodo."))
                else:
                    fotogrammi = m.raggruppa_tempo(dati_anim, passo, ind["modo"], lingua())
                    limiti_anim = m.soglie_colori(fotogrammi["valore"], st.session_state.get(f"met_{chiave}", "Quantili"),
                                                  st.session_state.get(f"cl_{chiave}", 6))
                    st.plotly_chart(figura_animata(m.carica_confini(livello_a), fotogrammi, ind["palette"], u, limiti_anim,
                                                   m.PASSI[passo][2], mare=livello_a == "Mari"), width="stretch", theme=None, config=CONFIG_GRAFICI)
                    animazione_corrente = dict(confini=m.carica_confini(livello_a), fotogrammi=fotogrammi,
                                               limiti=limiti_anim, durata=m.PASSI[passo][2], livello=livello_a)

    # ------------------------------------------------------------- città e luoghi
    with scheda_luoghi:
        preimpostati = modulo["luoghi"]
        tutti_comuni = comuni()
        if not tutti_comuni:
            st.caption("⚠️ " + MESSAGGIO_COMUNI)
        opzioni = [f"★ {k}" for k in preimpostati] + list(tutti_comuni)
        scelti = st.multiselect(t("Cerca un comune o scegli un luogo ★"), opzioni,
                                default=[f"★ {k}" for k in list(preimpostati)[:2]], key=f"luo_{chiave}",
                                placeholder=t("Scrivi il nome di un comune…"))
        sovrapposti = False
        if not annuale:
            vista_l = st.segmented_control(
                t("Grafico"), ["linea", "anni"], default="linea", key=f"vistal_{chiave}", required=True,
                format_func=lambda x: t("📈 Linea del tempo") if x == "linea" else t("🗓️ Anni sovrapposti"))
            sovrapposti = vista_l == "anni"
        c2, c3 = st.columns(2)
        raggio = c2.slider(t("Raggio per i comuni (km)"), 2, 30, 10, key=f"rag_{chiave}")
        anni_l = c3.slider(t("Anni"), a0, a1, (max(a0, a1 - (5 if sovrapposti else 3)), a1),
                           key=f"anniluo_{chiave}_{'s' if sovrapposti else 'l'}")
        if not scelti:
            st.info(t("Scrivi il nome di un comune o scegli un luogo per vedere come cambia nel tempo."))
        else:
            luoghi = {}
            for s in scelti:
                if s.startswith("★ "):
                    luoghi[s[2:]] = preimpostati[s[2:]]
                else:
                    lat, lon, _ = tutti_comuni[s]
                    luoghi[s] = (lat, lon, raggio)
            passo_l = "Anno per anno" if annuale else "Mese per mese"
            inizi_l = m.inizi_periodi(pd.Timestamp(anni_l[0], 1, 1), pd.Timestamp(anni_l[1], 12, 31), passo_l, ind["base"])
            try:
                with st.spinner(t("Calcolo in corso…")):
                    serie = ottieni(ind_id, "luoghi", inizi_l, passo_l, luoghi)
            except Exception as e:  # noqa: BLE001
                st.error(f"{t('Errore nel calcolo')}: {e}")
                serie = pd.DataFrame()
            if serie.empty:
                st.warning(t("Nessun dato disponibile per questa scelta."))
            else:
                principale = list(luoghi)[0]
                d0 = serie[serie["nome"] == principale]
                if not d0.empty:
                    alto, basso = d0.loc[d0["valore"].idxmax()], d0.loc[d0["valore"].idxmin()]
                    quando = (lambda x: str(x.year)) if annuale else mese
                    griglia([kpi(f"{t('Media')} · {principale}", fmt(d0["valore"].mean()), u),
                             kpi(t("Il più alto"), quando(alto["inizio"]), f"{fmt(alto['valore'])} {u}"),
                             kpi(t("Il più basso"), quando(basso["inizio"]), f"{fmt(basso['valore'])} {u}")])
                if sovrapposti:
                    c4, c5 = st.columns([2, 1], vertical_alignment="bottom")
                    luogo_s = c4.selectbox(t("Luogo da confrontare"), list(luoghi), key=f"luogos_{chiave}") \
                        if len(luoghi) > 1 else principale
                    con_normale = c5.toggle(t("Aggiungi il normale"), key=f"norms_{chiave}",
                                            help=t("Media 2019–2023 di ogni mese: richiede qualche secondo in più."))
                    normale_mesi = None
                    if con_normale:
                        n0 = max(m.ANNI_NORMALE[0], a0)
                        inizi_n = list(pd.date_range(pd.Timestamp(n0, 1, 1), pd.Timestamp(m.ANNI_NORMALE[1], 12, 1), freq="MS"))
                        try:
                            with st.spinner(t("Calcolo in corso…")):
                                dn = ottieni(ind_id, "luoghi", inizi_n, passo_l, {luogo_s: luoghi[luogo_s]})
                            dn = dn[dn["nome"] == luogo_s]
                            if not dn.empty:
                                normale_mesi = dn.groupby(pd.to_datetime(dn["inizio"]).dt.month)["valore"].mean()
                        except Exception as e:  # noqa: BLE001
                            st.caption(f"{t('Errore nel calcolo')}: {e}")
                    ds = serie[serie["nome"] == luogo_s]
                    st.plotly_chart(figura_anni(ds, u, normale_mesi, altezza=540 if da_telefono() else 480), width="stretch", theme=None, config=CONFIG_GRAFICI)
                    st.caption(t("Ogni linea è un anno: l'anno più recente è quello più spesso e luminoso. "
                                 "Passa il dito o il mouse su un mese per confrontare i valori."))
                else:
                    st.plotly_chart(figura_linee(serie, u), width="stretch", theme=None, config=CONFIG_GRAFICI)
                st.caption(f"{t('Ogni valore è la media su un cerchio intorno al luogo.')} {t('Fonte')}: {ind['fonte']}.")
                with st.expander(t("Tabella dei dati")):
                    if sovrapposti:
                        ds = serie[serie["nome"] == luogo_s]
                        date_s = pd.to_datetime(ds["inizio"])
                        tabella = ds.assign(anno=date_s.dt.year, mese_n=date_s.dt.month) \
                            .pivot_table(index="mese_n", columns="anno", values="valore").round(3)
                        tabella.columns = [str(c) for c in tabella.columns]
                        if normale_mesi is not None:
                            tabella[t("Normale")] = normale_mesi.reindex(tabella.index).round(3).values
                        tabella.index = [tr.MESI[lingua()][i - 1] for i in tabella.index]
                        nome_csv = f"spectra_{ind_id}_anni.csv"
                    else:
                        tabella = serie.pivot_table(index="inizio", columns="nome", values="valore").round(3)
                        tabella.index = tabella.index.strftime("%Y" if annuale else "%Y-%m")
                        nome_csv = f"spectra_{ind_id}_luoghi.csv"
                    st.dataframe(tabella, width="stretch")
                    st.download_button(t("⬇️ Scarica CSV"), tabella.to_csv().encode("utf-8"),
                                       file_name=nome_csv, mime="text/csv", key=f"csvl_{chiave}")

    # ------------------------------------------------------------- condividi
    with scheda_condividi:
        st.markdown(t("Scarica questa mappa come immagine o animazione, con titolo, legenda e fonte, pronta per i social."))
        formato = st.selectbox(t("Formato"), list(esporta.FORMATI), key=f"fmt_{chiave}")
        c1, c2 = st.columns(2)
        with c1.container(border=True):
            if mappa_corrente is None:
                st.caption(t("Prima apri la mappa per scegliere che cosa mostrare."))
            else:
                mc = mappa_corrente
                firma = (ind_id, mc["livello"], mc["periodo"], mc["vista"], formato, lingua())
                if st.button(t("🖼️ Crea l'immagine"), key=f"png_{chiave}", type="primary", use_container_width=True):
                    with st.spinner(t("Calcolo in corso…")):
                        sotto = f"{fmt_livello(mc['livello'])} · {mc['unita']}"
                        png = esporta.immagine_mappa(
                            mc["confini"], mc["valori"].to_dict(), colori_classi(mc["palette"], len(mc["limiti"]) - 1),
                            mc["limiti"], nome_ind(ind_id), sotto, mc["unita"], ind["fonte"], formato, mc["periodo"],
                            terra=m.carica_confini("Regioni") if mc["livello"] == "Mari" else None)
                    st.session_state[f"png_fatto_{chiave}"] = (firma, png)
                salvato = st.session_state.get(f"png_fatto_{chiave}")
                if salvato and salvato[0] == firma:  # resta visibile finché non cambi la mappa
                    st.image(salvato[1])
                    st.download_button(t("⬇️ Scarica l'immagine (PNG)"), salvato[1], file_name=f"spectra_{ind_id}.png",
                                       mime="image/png", key=f"dlpng_{chiave}", use_container_width=True)
        with c2.container(border=True):
            st.caption(t("La GIF usa il passo e il periodo scelti nella scheda Animazione."))
            if animazione_corrente is not None:
                ac = animazione_corrente
                firma = (ind_id, ac["livello"], tuple(ac["fotogrammi"]["etichetta"].unique()), formato, lingua())
                if st.button(t("🎞️ Crea la GIF animata"), key=f"gif_{chiave}", type="primary", use_container_width=True):
                    with st.spinner(t("Calcolo in corso…")):
                        fot = ac["fotogrammi"]
                        ordine = fot.drop_duplicates("etichetta").sort_values("inizio")["etichetta"]
                        elenco = [(e, fot[fot["etichetta"] == e].set_index("nome")["valore"].to_dict()) for e in ordine]
                        gif = esporta.gif_animazione(
                            ac["confini"], elenco, colori_classi(ind["palette"], len(ac["limiti"]) - 1), ac["limiti"],
                            nome_ind(ind_id), f"{fmt_livello(ac['livello'])} · {u}", u, ind["fonte"], formato, ac["durata"],
                            terra=m.carica_confini("Regioni") if ac["livello"] == "Mari" else None)
                    st.session_state[f"gif_fatta_{chiave}"] = (firma, gif)
                salvato = st.session_state.get(f"gif_fatta_{chiave}")
                if salvato and salvato[0] == firma:
                    st.image(salvato[1])
                    st.download_button(t("⬇️ Scarica la GIF"), salvato[1], file_name=f"spectra_{ind_id}.gif",
                                       mime="image/gif", key=f"dlgif_{chiave}", use_container_width=True)

    # ------------------------------------------------------------- scienza
    with scheda_scienza:
        st.markdown(f"### {nome_ind(ind_id)}")
        st.markdown(spiegazione(ind_id))
        st.markdown(f"**{t('Come leggere la mappa.')}** " + t(
            "Ogni colore è una fascia di valori. Con i quantili ogni colore ha lo stesso numero di aree, utile per dire chi sta "
            "sopra e chi sotto; con gli intervalli uguali ogni colore copre la stessa ampiezza di valori, utile per vedere quanto "
            "sono grandi le differenze. Nella vista «differenza dal normale» il blu (o il marrone) indica valori sotto la media "
            "2019–2023 e il rosso (o il verde) valori sopra."))
        fine = str(a1) if annuale else mese(m.ultimo_periodo(ind_id))
        st.caption(f"{t('Fonte')}: {ind['fonte']} · {t('Unità')}: {u} · {t('Dati dal')} {a0} {t('a')} {fine}.")
