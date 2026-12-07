"""
Interfaccia di SPECTRA: stile, mappe, grafici e pagina di ogni sezione.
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

import motore as m
from moduli import INDICATORI, STORIE

# Colori dell'interfaccia
SFONDO, PANNELLO, TESTO, TENUE = "#070B18", "#0E1630", "#E8EEF9", "#8FA3C7"
ACCENTO, ACCENTO_2 = "#3DDCFF", "#B98CFF"
GRIGLIA = "rgba(255,255,255,0.08)"

# Mappa senza cartina di sfondo (nessun servizio esterno): solo il colore del pannello
STILE_MAPPA = {"version": 8, "sources": {}, "layers": [
    {"id": "sfondo", "type": "background", "paint": {"background-color": PANNELLO}}]}
VISTA_ITALIA = dict(style=STILE_MAPPA, center=dict(lat=41.9, lon=12.5), zoom=4.6)

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap');
h1, h2, h3, h4 {{ font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -0.02em; }}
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
.spectra-chip {{ display: inline-block; padding: 3px 12px; border-radius: 999px; margin: 10px 8px 0 0;
  border: 1px solid rgba(61,220,255,.35); background: rgba(61,220,255,.08); color: #BFEFFF; font-size: .82rem; }}
.spectra-kpi {{ background: {PANNELLO}; border: 1px solid rgba(255,255,255,.08); border-radius: 14px;
  padding: 14px 16px; height: 100%; }}
.spectra-kpi .etichetta {{ color: {TENUE}; font-size: .74rem; text-transform: uppercase; letter-spacing: .08em; }}
.spectra-kpi .valore {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.65rem; font-weight: 700; color: {TESTO};
  line-height: 1.2; margin-top: 4px; }}
.spectra-kpi .nota {{ color: {TENUE}; font-size: .85rem; margin-top: 2px; }}
.spectra-kpi .variazione {{ color: {ACCENTO}; font-weight: 600; }}
.spectra-storia {{ border-left: 3px solid {ACCENTO}; background: rgba(61,220,255,.07); padding: 10px 14px;
  border-radius: 0 10px 10px 0; margin: 6px 0 10px 0; color: {TESTO}; }}
[data-testid="stSidebar"] {{ background: #0A1022; }}
.spectra-hero.compatto {{ padding: 18px 24px; }}
.spectra-hero.compatto .titolo {{ font-size: 1.9rem; }}
.spectra-hero.compatto .sotto {{ font-size: .98rem; margin-top: 4px; }}
.spectra-kpi {{ min-height: 112px; }}
.spectra-sezione {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.35rem; font-weight: 700; color: {TESTO};
  margin: 22px 0 10px 0; padding-left: 10px; border-left: 3px solid {ACCENTO}; }}
.spectra-etichetta {{ color: {TENUE}; font-size: .78rem; text-transform: uppercase; letter-spacing: .08em;
  margin: 2px 0 6px 0; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-color: rgba(255,255,255,.08) !important; border-radius: 14px; }}
div[data-testid="stTabs"] button p {{ font-size: 1rem; }}
.block-container {{ padding-top: 3.2rem; max-width: 1400px; }}
</style>
"""


def applica_stile() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(titolo: str, sottotitolo: str, chips: list[str], icona: str = "", compatto: bool = False) -> None:
    chip_html = "".join(f'<span class="spectra-chip">{c}</span>' for c in chips)
    icona_html = f'<span style="font-size:{1.7 if compatto else 2.2}rem;margin-right:10px">{icona}</span>' if icona else ""
    classe = "spectra-hero compatto" if compatto else "spectra-hero"
    st.markdown(f'<div class="{classe}">{icona_html}<span class="titolo">{titolo}</span>'
                f'<div class="sotto">{sottotitolo}</div>{chip_html}</div>', unsafe_allow_html=True)


def kpi(etichetta: str, valore: str, nota: str = "") -> str:
    return (f'<div class="spectra-kpi"><div class="etichetta">{etichetta}</div>'
            f'<div class="valore">{valore}</div><div class="nota">{nota}</div></div>')


def _fmt(x: float) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    return f"{x:,.2f}".replace(",", "·").replace(".", ",").replace("·", ".") if abs(x) < 10 else \
        f"{x:,.1f}".replace(",", "·").replace(".", ",").replace("·", ".")


def _mese(t: pd.Timestamp) -> str:
    return f"{m.NOMI_MESI[t.month - 1]} {t.year}"


# ---------------------------------------------------------------------------
# Dati: dimostrativi, precalcolati o calcolati al momento
# ---------------------------------------------------------------------------

def reale() -> bool:
    return st.session_state.get("modalita", "").startswith("Dati reali")


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def _calcola_gee(ind_id: str, bersaglio: str, luoghi: tuple, inizi: tuple, unita: str, quantita: int,
                 progetto: str) -> pd.DataFrame:
    diz = {nome: (lat, lon, r) for nome, lat, lon, r in luoghi}
    return m.calcola_gee(ind_id, m.bersagli(bersaglio, diz), list(inizi), unita, quantita)


@st.cache_data(show_spinner=False)
def _precalcolati(ind_id: str, bersaglio: str):
    return m.leggi_precalcolati(ind_id, bersaglio)


def ottieni(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], passo: str, luoghi: dict | None = None) -> pd.DataFrame:
    """Valori per ogni area (o luogo) e periodo. Dimostrativa: inventati.
    Reale: prima i file precalcolati, poi Earth Engine per ciò che manca, un anno alla volta."""
    vuoto = pd.DataFrame(columns=["nome", "inizio", "valore"])
    luoghi = luoghi or {}
    inizi = m.disponibili(ind_id, inizi)
    if not inizi or (bersaglio == "luoghi" and not luoghi):
        return vuoto
    if not reale():
        return m.demo(ind_id, m.bersagli(bersaglio, luoghi), inizi, passo)

    unita, quantita, _ = m.PASSI[passo]
    if INDICATORI[ind_id]["base"] == "year":
        unita, quantita = "year", 1
    elif passo not in m.PASSI_BREVI:
        unita, quantita = "month", 1

    nomi = set(luoghi) if bersaglio == "luoghi" else {a["nome"] for a in m.bersagli(bersaglio)}
    trovati, mancanti = vuoto, list(inizi)
    if passo not in m.PASSI_BREVI:
        file = _precalcolati(ind_id, bersaglio)
        if file is not None:
            trovati = file[file["inizio"].isin(inizi) & file["nome"].isin(nomi)]
            # un periodo conta come presente solo se ci sono tutti i luoghi richiesti
            completi = trovati.groupby("inizio")["nome"].nunique()
            # per regioni e province basta metà delle aree (alcune possono non avere dati, es. per le nuvole)
            soglia = len(nomi) if bersaglio == "luoghi" else max(1, len(nomi) // 2)
            presenti = set(completi[completi >= soglia].index)
            trovati = trovati[trovati["inizio"].isin(presenti)]
            mancanti = [t for t in inizi if t not in presenti]
    if not mancanti:
        return trovati
    if not st.session_state.get("ee_pronto"):
        if trovati.empty:
            raise RuntimeError("questo periodo non è nei dati precalcolati e Earth Engine non è collegato")
        st.caption(f"Mostro solo i periodi già precalcolati: ne mancano {len(mancanti)} su {len(inizi)}.")
        return trovati

    # un gruppo per anno (per mese con i passi giornalieri): ogni gruppo resta in memoria e si riusa
    gruppi: dict = {}
    for t in mancanti:
        gruppi.setdefault((t.year, t.month if unita == "day" else 0), []).append(t)
    luoghi_t = tuple(sorted((k, *v) for k, v in luoghi.items()))
    barra = st.progress(0.0, text="Calcolo sui server di Earth Engine…") if len(gruppi) > 1 else None
    pezzi = [trovati]
    for n, gruppo in enumerate(gruppi.values()):
        pezzi.append(_calcola_gee(ind_id, bersaglio, luoghi_t, tuple(t.strftime("%Y-%m-%d") for t in gruppo),
                                  unita, quantita, st.session_state.get("progetto", "")))
        if barra:
            barra.progress((n + 1) / len(gruppi), text=f"Calcolo sui server di Earth Engine… {n + 1}/{len(gruppi)}")
    if barra:
        barra.empty()
    return pd.concat(pezzi, ignore_index=True)


@st.cache_data(show_spinner=False)
def comuni() -> dict:
    """Tutti i comuni italiani: 'Nome (PR)' -> (lat, lon). Vuoto se il file manca."""
    percorso = Path(__file__).parent / "confini" / "comuni.csv"
    if not percorso.exists():
        return {}
    d = pd.read_csv(percorso, keep_default_na=False)
    return {f"{r.nome} ({r.provincia})": (r.lat, r.lon) for r in d.itertuples()}


# ---------------------------------------------------------------------------
# Mappe e grafici
# ---------------------------------------------------------------------------

def colori_classi(nome_palette: str, classi: int) -> list[str]:
    base = getattr(px.colors.sequential, nome_palette, px.colors.sequential.YlOrRd)
    return px.colors.sample_colorscale(base, [min(1.0, 0.08 + 0.92 * i / max(classi - 1, 1)) for i in range(classi)])


def scala_a_livelli(nome_palette: str, classi: int) -> list:
    """Un colore pieno per ogni classe, tutte della stessa altezza nella legenda."""
    scala = []
    for i, colore in enumerate(colori_classi(nome_palette, classi)):
        scala += [[i / classi, colore], [(i + 1) / classi, colore]]
    return scala


def _livelli(valori: pd.Series, limiti: list[float]) -> np.ndarray:
    classi = len(limiti) - 1
    livelli = np.clip(np.digitize(valori, limiti[1:-1]), 0, classi - 1).astype(float)
    livelli[valori.isna().to_numpy()] = np.nan
    return livelli


def _strato(confini: dict, nomi: list, valori: pd.Series, ind: dict, limiti: list[float], **colorbar):
    classi = len(limiti) - 1
    return go.Choroplethmap(
        geojson=confini, locations=nomi, featureidkey="properties.nome",
        z=_livelli(valori, limiti), zmin=-0.5, zmax=classi - 0.5,
        colorscale=scala_a_livelli(ind["palette"], classi),
        customdata=valori.to_numpy(), marker_line_width=0.6, marker_line_color=SFONDO, marker_opacity=0.95,
        colorbar=dict(title=dict(text=ind["unita"], font=dict(color=TESTO)), tickvals=[i - 0.5 for i in range(classi + 1)],
                      ticktext=[_fmt(x) for x in limiti], tickfont=dict(color=TESTO), outlinewidth=0, thickness=16,
                      **colorbar),
        hovertemplate="<b>%{location}</b><br>%{customdata:,.2f} " + ind["unita"] + "<extra></extra>",
    )


def _layout_scuro(figura: go.Figure, altezza: int) -> None:
    figura.update_layout(map=VISTA_ITALIA, height=altezza, paper_bgcolor=PANNELLO, plot_bgcolor=PANNELLO,
                         font=dict(color=TESTO, size=13), margin=dict(l=0, r=0, t=0, b=0),
                         hoverlabel=dict(bgcolor=SFONDO, font_color=TESTO, bordercolor=ACCENTO))


def figura_statica(confini: dict, valori: pd.DataFrame, ind: dict, limiti: list[float]) -> go.Figure:
    nomi = [f["properties"]["nome"] for f in confini["features"]]
    serie = valori.set_index("nome")["valore"].reindex(nomi)
    figura = go.Figure(data=[_strato(confini, nomi, serie, ind, limiti, len=0.75)])
    _layout_scuro(figura, 560)
    return figura


def figura_classifica(valori: pd.DataFrame, ind: dict, limiti: list[float], quanti: int = 10) -> go.Figure:
    """Le aree con i valori più alti, come barre colorate con gli stessi colori della mappa."""
    ordinati = valori.dropna().sort_values("valore", ascending=False).head(quanti).iloc[::-1]
    colori = colori_classi(ind["palette"], len(limiti) - 1)
    classe = _livelli(ordinati["valore"].reset_index(drop=True), limiti).astype(int)
    figura = go.Figure(go.Bar(
        x=ordinati["valore"], y=ordinati["nome"], orientation="h", marker_color=[colori[c] for c in classe],
        text=[_fmt(v) for v in ordinati["valore"]], textposition="outside", textfont=dict(color=TESTO),
        hovertemplate="%{y}: %{x:,.2f}<extra></extra>", cliponaxis=False))
    figura.update_layout(height=470, paper_bgcolor=PANNELLO, plot_bgcolor=PANNELLO,
                         font=dict(color=TESTO, size=12), margin=dict(l=10, r=50, t=10, b=10),
                         xaxis=dict(visible=False), yaxis=dict(tickfont=dict(color=TESTO), automargin=True))
    return figura


def figura_animata(confini: dict, fotogrammi: pd.DataFrame, ind: dict, limiti: list[float], durata_ms: int) -> go.Figure:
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
        return _mese(d) if lungo else f"{d.day} {m.NOMI_MESI[d.month - 1]}"

    def titolo(e):  # i fotogrammi sostituiscono tutte le annotazioni: la didascalia va qui
        return [
            dict(text=f"<b>{e}</b>", x=0.01, y=0.995, xref="paper", yref="paper", xanchor="left", yanchor="top",
                 showarrow=False, font=dict(size=26, color=ACCENTO, family="Space Grotesk, sans-serif"),
                 bgcolor="rgba(7,11,24,0.75)", borderpad=8),
            dict(text="Media di tutte le aree · il punto è il periodo mostrato", x=0, y=0.215, xref="paper",
                 yref="paper", xanchor="left", showarrow=False, font=dict(size=12, color=TENUE)),
        ]

    figura = make_subplots(rows=2, cols=1, row_heights=[0.8, 0.2], vertical_spacing=0.06,
                           specs=[[{"type": "map"}], [{"type": "xy"}]])
    figura.add_trace(_strato(confini, nomi, tabella[etichette[0]], ind, limiti, len=0.62, y=0.62), row=1, col=1)
    figura.add_trace(go.Scatter(x=giorni, y=media.values, mode="lines", line=dict(color=TENUE, width=2),
                                hovertemplate="%{y:,.2f}<extra></extra>"), row=2, col=1)
    figura.add_trace(go.Scatter(x=[giorni[0]], y=[media.iloc[0]], mode="markers",
                                marker=dict(size=14, color=ACCENTO, line=dict(color=SFONDO, width=2)),
                                hoverinfo="skip"), row=2, col=1)
    figura.frames = [
        go.Frame(name=e, traces=[0, 2], layout=dict(annotations=titolo(e)),
                 data=[go.Choroplethmap(z=_livelli(tabella[e], limiti), customdata=tabella[e].to_numpy()),
                       go.Scatter(x=[d], y=[media[e]])])
        for e, d in zip(etichette, giorni)
    ]
    _layout_scuro(figura, 880)
    figura.update_layout(
        showlegend=False, annotations=titolo(etichette[0]), margin=dict(l=70, r=10, t=10, b=120),
        updatemenus=[dict(
            type="buttons", direction="left", x=0.0, y=-0.05, xanchor="left", yanchor="top", showactive=False,
            bgcolor=SFONDO, bordercolor=ACCENTO, font=dict(color=ACCENTO, size=14),
            buttons=[
                dict(label="▶ Avvia", method="animate",
                     args=[None, {"frame": {"duration": durata_ms, "redraw": True}, "fromcurrent": True,
                                  "transition": {"duration": 0}}]),
                dict(label="⏸ Pausa", method="animate",
                     args=[[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]),
            ],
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
    figura.update_yaxes(title_text=ind["unita"], row=2, col=1, gridcolor=GRIGLIA, color=TESTO, zeroline=False)
    figura.update_xaxes(row=2, col=1, gridcolor=GRIGLIA, color=TESTO, tickvals=tacche, ticktext=[corta(d) for d in tacche])
    return figura


def figura_linee(serie: pd.DataFrame, ind: dict) -> go.Figure:
    colori = [ACCENTO, ACCENTO_2, "#FFC857", "#5BE3A3", "#FF7A90", "#7AA2FF", "#F4A261", "#E9F5FF"]
    figura = go.Figure()
    for i, (nome, d) in enumerate(serie.sort_values("inizio").groupby("nome", sort=False)):
        figura.add_trace(go.Scatter(x=d["inizio"], y=d["valore"], name=nome, mode="lines+markers",
                                    line=dict(color=colori[i % len(colori)], width=2.5), marker=dict(size=5),
                                    hovertemplate=f"<b>{nome}</b><br>%{{x|%m/%Y}}: %{{y:,.2f}} {ind['unita']}<extra></extra>"))
    figura.update_layout(height=460, paper_bgcolor=PANNELLO, plot_bgcolor=PANNELLO, font=dict(color=TESTO),
                         margin=dict(l=10, r=10, t=40, b=10), hovermode="x unified",
                         legend=dict(orientation="h", y=1.12, font=dict(color=TESTO)),
                         yaxis=dict(title=ind["unita"], gridcolor=GRIGLIA, zeroline=False),
                         xaxis=dict(gridcolor=GRIGLIA, tickformat="%m/%Y"))
    return figura


# ---------------------------------------------------------------------------
# Pagina di una sezione
# ---------------------------------------------------------------------------

def _applica_storia(mod_id: str, storia: dict) -> None:
    ind_id = storia["indicatore"]
    chiave = f"{mod_id}_{ind_id}"
    st.session_state[f"ind_{mod_id}"] = INDICATORI[ind_id]["nome"]
    st.session_state[f"anno_{chiave}"] = storia["anno"]
    if INDICATORI[ind_id]["base"] != "year":
        st.session_state[f"st_{chiave}"] = storia["stagione"]
    st.session_state[f"storia_{mod_id}"] = storia["titolo"]


def _numeri_chiave(ind_id: str, ind: dict) -> None:
    """Quattro numeri in evidenza: media italiana dell'ultimo periodo, confronto con un anno prima,
    regione più alta e più bassa."""
    ultimo = m.ultimo_periodo(ind_id)
    annuale = ind["base"] == "year"
    prima = pd.Timestamp(ultimo.year - 1, ultimo.month, 1)
    passo = "Anno per anno" if annuale else "Mese per mese"
    try:
        dati = ottieni(ind_id, "Regioni", [prima, ultimo], passo)
    except Exception:  # noqa: BLE001
        return
    ora, allora = dati[dati["inizio"] == ultimo], dati[dati["inizio"] == prima]
    if ora.empty:
        return
    etichetta = str(ultimo.year) if annuale else _mese(ultimo)
    media_ora = ora["valore"].mean()
    variazione, confronto = "", ""
    if not allora.empty:
        diff = media_ora - allora["valore"].mean()
        freccia = "▲" if diff > 0 else "▼"
        variazione = f'<span class="variazione">{freccia} {_fmt(abs(diff))}</span>'
        confronto = "rispetto a " + (str(prima.year) if annuale else _mese(prima))
    alta = ora.loc[ora["valore"].idxmax()]
    bassa = ora.loc[ora["valore"].idxmin()]
    colonne = st.columns(4)
    colonne[0].markdown(kpi(f"Media delle regioni · {etichetta}", f"{_fmt(media_ora)}", ind["unita"]), unsafe_allow_html=True)
    colonne[1].markdown(kpi("Rispetto a un anno prima", variazione or "—", confronto or "nessun dato dell'anno prima"), unsafe_allow_html=True)
    colonne[2].markdown(kpi("Valore più alto", alta["nome"], f"{_fmt(alta['valore'])} {ind['unita']}"), unsafe_allow_html=True)
    colonne[3].markdown(kpi("Valore più basso", bassa["nome"], f"{_fmt(bassa['valore'])} {ind['unita']}"), unsafe_allow_html=True)


def pagina_modulo(modulo: dict) -> None:
    mod_id = modulo["id"]
    nomi_ind = {INDICATORI[i]["nome"]: i for i in modulo["indicatori"]}
    st.session_state.setdefault(f"ind_{mod_id}", list(nomi_ind)[0])

    hero(modulo["titolo"], modulo["descrizione"],
         [f"{len(nomi_ind)} indicatori", "regioni · province · comuni", "dati satellitari aperti"]
         + ([] if reale() else ["⚠️ dati dimostrativi"]), icona=modulo["icona"], compatto=True)

    pannello = st.container(border=True)
    with pannello:
        if len(nomi_ind) > 1:
            st.markdown('<div class="spectra-etichetta">Che cosa vuoi vedere</div>', unsafe_allow_html=True)
            scelto = st.segmented_control("Indicatore", list(nomi_ind), key=f"ind_{mod_id}",
                                          label_visibility="collapsed") or list(nomi_ind)[0]
        else:
            scelto = list(nomi_ind)[0]
    ind_id = nomi_ind[scelto]
    ind = INDICATORI[ind_id]
    chiave = f"{mod_id}_{ind_id}"
    a0, a1 = m.anni(ind_id)
    annuale = ind["base"] == "year"

    storie = STORIE.get(mod_id, [])
    if storie:
        with pannello:
            st.markdown('<div class="spectra-etichetta">📖 Storie da esplorare · un clic e la mappa va al punto giusto</div>',
                        unsafe_allow_html=True)
            colonne = st.columns(4)
            for col, storia in zip(colonne, storie):
                col.button(storia["titolo"], key=f"btn_{mod_id}_{storia['titolo']}", use_container_width=True,
                           on_click=_applica_storia, args=(mod_id, storia))
            attiva = st.session_state.get(f"storia_{mod_id}")
            storia = next((x for x in storie if x["titolo"] == attiva and x["indicatore"] == ind_id), None)
            if storia:
                st.markdown(f'<div class="spectra-storia"><b>{storia["titolo"]}.</b> {storia["testo"]}</div>',
                            unsafe_allow_html=True)

    _numeri_chiave(ind_id, ind)

    scheda_mappa, scheda_anim, scheda_luoghi, scheda_scienza = st.tabs(
        ["🗺️ Mappa", "🎞️ Animazione", "📍 Città e luoghi", "🔬 La scienza"])

    # ------------------------------------------------------------- mappa
    with scheda_mappa:
        st.session_state.setdefault(f"anno_{chiave}", a1)
        st.session_state.setdefault(f"st_{chiave}", "Tutto l'anno")
        c1, c2, c3, c4 = st.columns([1.2, 1, 1.3, 0.8], vertical_alignment="bottom")
        livello = c1.segmented_control("Suddivisione", ["Regioni", "Province"], default="Regioni",
                                       key=f"liv_{chiave}") or "Regioni"
        anno = c2.selectbox("Anno", list(range(a1, a0 - 1, -1)), key=f"anno_{chiave}")
        stagione = "Tutto l'anno" if annuale else c3.selectbox("Periodo", list(m.STAGIONI), key=f"st_{chiave}")
        with c4.popover("🎨 Colori", use_container_width=True):
            metodo = st.radio("Come dividere i colori", ["Quantili", "Intervalli uguali"], key=f"met_{chiave}",
                              help="Quantili: ogni colore ha lo stesso numero di aree (utile per confrontare). "
                                   "Intervalli uguali: ogni colore copre la stessa fascia di valori (utile per vedere i salti).")
            classi = st.slider("Numero di livelli di colore", 3, 9, 6, key=f"cl_{chiave}")

        inizi = [pd.Timestamp(anno, 1, 1)] if annuale else m.mesi_del_periodo(anno, stagione)
        try:
            with st.spinner("Calcolo in corso…"):
                mensili = ottieni(ind_id, livello, inizi, "Anno per anno" if annuale else "Mese per mese")
        except Exception as e:  # noqa: BLE001
            st.error(f"Errore nel calcolo: {e}")
            mensili = pd.DataFrame(columns=["nome", "inizio", "valore"])
        valori = (mensili.groupby("nome")["valore"].agg(lambda s: m.aggrega(s, ind["modo"])).reset_index()
                  if not mensili.empty else mensili)

        if valori.empty or valori["valore"].dropna().empty:
            st.warning("Nessun dato per questa scelta: prova un altro periodo.")
        else:
            limiti = m.soglie_colori(valori["valore"], metodo, classi)
            col_mappa, col_classifica = st.columns([3, 2])
            with col_mappa:
                st.plotly_chart(figura_statica(m.carica_confini(livello), valori, ind, limiti), width="stretch",
                                theme=None)
            with col_classifica:
                st.markdown(f'<div class="spectra-etichetta">I 10 valori più alti · '
                            f'<span style="text-transform:none">{ind["unita"]}</span></div>',
                            unsafe_allow_html=True)
                st.plotly_chart(figura_classifica(valori, ind, limiti), width="stretch", theme=None)
                st.download_button("⬇️ Scarica i dati (CSV)",
                                   valori.dropna().sort_values("valore", ascending=False).round(4)
                                   .to_csv(index=False).encode("utf-8"),
                                   file_name=f"spectra_{ind_id}_{livello.lower()}_{anno}.csv", mime="text/csv",
                                   key=f"csv_{chiave}")
            periodo = str(anno) if stagione == "Tutto l'anno" else f"{stagione.split(' (')[0].lower()} {anno}"
            somma = " (somma dei mesi)" if ind["modo"] == "somma" and not annuale else ""
            st.caption(f"{ind['nome']} · {periodo}{somma}. Passa il mouse su un'area per leggere il valore; "
                       f"le aree senza colore non hanno dati. Fonte: {ind['fonte']}.")
            ultimo = m.ultimo_periodo(ind_id)
            if not annuale and max(inizi) >= ultimo:
                st.caption(f"⏳ Periodo non ancora completo: i dati arrivano fino a {_mese(ultimo)}"
                           f"{' (mese in corso compreso)' if ind.get('ritardo', 1) == 0 else ''}.")

    # ------------------------------------------------------------- animazione
    with scheda_anim:
        st.caption("Guarda come cambiano i colori nel tempo. Premi ▶ Avvia o trascina il cursore: il periodo in "
                   "alto e il punto sul grafico mostrano dove sei. La scala dei colori resta la stessa.")
        passi = ind["passi"]
        a, b = st.columns([1, 2])
        predefinito = "Mese per mese" if "Mese per mese" in passi else passi[0]
        passo = a.selectbox("Passo", passi, index=passi.index(predefinito), key=f"passo_{chiave}")
        livello_a = a.segmented_control("Suddivisione", ["Regioni", "Province"], default="Regioni",
                                        key=f"liva_{chiave}") or "Regioni"
        with b:
            periodo_anim = _scegli_periodo_animazione(ind_id, passo, chiave)
        if passo == "Giorno per giorno":
            st.caption("Un singolo giorno ha molti buchi: con nuvole o neve il satellite non misura.")
        if periodo_anim is not None:
            inizi_anim = m.disponibili(ind_id, m.inizi_periodi(*periodo_anim, passo, ind["base"]))
            pronto = True
            if reale() and len(inizi_anim) > 24:
                firma = (ind_id, livello_a, passo, periodo_anim)
                st.info(f"Servono {len(inizi_anim)} periodi: con i dati reali il primo calcolo può richiedere "
                        "qualche minuto (poi resta in memoria).")
                if st.button("▶ Prepara l'animazione", key=f"prep_{chiave}", type="primary"):
                    st.session_state[f"anim_ok_{chiave}"] = firma
                pronto = st.session_state.get(f"anim_ok_{chiave}") == firma
            if pronto:
                try:
                    dati_anim = ottieni(ind_id, livello_a, inizi_anim, passo)
                except Exception as e:  # noqa: BLE001
                    st.error(f"Errore nel calcolo: {e}")
                    dati_anim = pd.DataFrame()
                if dati_anim.empty:
                    st.warning("Nessun dato per l'animazione in questo periodo.")
                else:
                    fotogrammi = m.raggruppa_tempo(dati_anim, passo, ind["modo"])
                    metodo_a = st.session_state.get(f"met_{chiave}", "Quantili")
                    classi_a = st.session_state.get(f"cl_{chiave}", 6)
                    limiti_anim = m.soglie_colori(fotogrammi["valore"], metodo_a, classi_a)
                    st.plotly_chart(figura_animata(m.carica_confini(livello_a), fotogrammi, ind, limiti_anim,
                                                   m.PASSI[passo][2]), width="stretch", theme=None)

    # ------------------------------------------------------------- città e luoghi
    with scheda_luoghi:
        preimpostati = modulo["luoghi"]
        tutti_comuni = comuni()
        if not tutti_comuni:
            st.caption("⚠️ Elenco dei comuni non trovato: carica il file confini/comuni.csv nel repository.")
        opzioni = [f"★ {k}" for k in preimpostati] + list(tutti_comuni)
        c1, c2, c3 = st.columns([3, 1, 1])
        scelti = c1.multiselect("Cerca un comune o scegli un luogo ★", opzioni,
                                default=[f"★ {k}" for k in list(preimpostati)[:2]], key=f"luo_{chiave}",
                                placeholder="Scrivi il nome di un comune…",
                                help="I luoghi con ★ sono suggeriti per questo tema. Puoi cercare uno qualsiasi "
                                     "dei circa 7.900 comuni italiani.")
        raggio = c2.slider("Raggio per i comuni (km)", 2, 30, 10, key=f"rag_{chiave}",
                           help="Il valore è la media su un cerchio di questo raggio intorno al comune.")
        anni_l = c3.slider("Anni", a0, a1, (max(a0, a1 - 3), a1), key=f"anniluo_{chiave}")
        if not scelti:
            st.info("Scrivi il nome di un comune o scegli un luogo per vedere come cambia nel tempo.")
        else:
            luoghi = {}
            for s in scelti:
                if s.startswith("★ "):
                    luoghi[s[2:]] = preimpostati[s[2:]]
                else:
                    lat, lon = tutti_comuni[s]
                    luoghi[s] = (lat, lon, raggio)
            passo_l = "Anno per anno" if annuale else "Mese per mese"
            inizi_l = m.inizi_periodi(pd.Timestamp(anni_l[0], 1, 1), pd.Timestamp(anni_l[1], 12, 31), passo_l, ind["base"])
            try:
                with st.spinner("Calcolo in corso…"):
                    serie = ottieni(ind_id, "luoghi", inizi_l, passo_l, luoghi)
            except Exception as e:  # noqa: BLE001
                st.error(f"Errore nel calcolo: {e}")
                serie = pd.DataFrame()
            if serie.empty:
                st.warning("Nessun dato disponibile per questa scelta.")
            else:
                principale = list(luoghi)[0]
                d0 = serie[serie["nome"] == principale]
                if not d0.empty:
                    alto, basso = d0.loc[d0["valore"].idxmax()], d0.loc[d0["valore"].idxmin()]
                    quando = (lambda t: str(t.year)) if annuale else _mese
                    k = st.columns(3)
                    k[0].markdown(kpi(f"Media · {principale}", _fmt(d0["valore"].mean()), ind["unita"]), unsafe_allow_html=True)
                    k[1].markdown(kpi("Il più alto", quando(alto["inizio"]), f"{_fmt(alto['valore'])} {ind['unita']}"),
                                  unsafe_allow_html=True)
                    k[2].markdown(kpi("Il più basso", quando(basso["inizio"]), f"{_fmt(basso['valore'])} {ind['unita']}"),
                                  unsafe_allow_html=True)
                st.plotly_chart(figura_linee(serie, ind), width="stretch", theme=None)
                st.caption(f"Ogni valore è la media su un cerchio intorno al luogo. Fonte: {ind['fonte']}.")
                with st.expander("Tabella dei dati"):
                    tabella = serie.pivot_table(index="inizio", columns="nome", values="valore").round(3)
                    tabella.index = tabella.index.strftime("%Y" if annuale else "%Y-%m")
                    st.dataframe(tabella, width="stretch")
                    st.download_button("⬇️ Scarica CSV", tabella.to_csv().encode("utf-8"),
                                       file_name=f"spectra_{ind_id}_luoghi.csv", mime="text/csv", key=f"csvl_{chiave}")

    # ------------------------------------------------------------- scienza
    with scheda_scienza:
        st.markdown(f"### {ind['nome']}")
        st.markdown(ind["spiegazione"])
        st.markdown(
            "**Come leggere la mappa.** Ogni colore è una fascia di valori. Con i *quantili* ogni colore ha lo "
            "stesso numero di aree, utile per dire chi sta sopra e chi sotto; con gli *intervalli uguali* ogni "
            "colore copre la stessa ampiezza di valori, utile per vedere quanto sono grandi le differenze."
        )
        st.caption(f"Fonte: {ind['fonte']} · Unità: {ind['unita']} · Dati dal {a0} a {_mese(m.ultimo_periodo(ind_id)) if not annuale else a1}.")


def _scegli_periodo_animazione(ind_id: str, passo: str, chiave: str):
    a0, a1 = m.anni(ind_id)
    limiti_passo = {"Giorno per giorno": 92, "Settimana per settimana": 730}
    if passo in limiti_passo:
        oggi = date.today()
        predefinito = {"Giorno per giorno": (oggi - timedelta(days=60), oggi - timedelta(days=2)),
                       "Settimana per settimana": (oggi - timedelta(days=365), oggi - timedelta(days=2))}[passo]
        scelta = st.date_input("Dal … al …", value=predefinito, min_value=date(2018, 7, 1), max_value=oggi,
                               format="DD/MM/YYYY", key=f"date_{chiave}_{passo}")
        if not isinstance(scelta, (list, tuple)) or len(scelta) != 2:
            st.info("Scegli la data di inizio e quella di fine.")
            return None
        inizio, fine = pd.Timestamp(scelta[0]), pd.Timestamp(scelta[1])
        massimo = limiti_passo[passo]
        if (fine - inizio).days > massimo:
            fine = inizio + pd.Timedelta(days=massimo)
            st.caption(f"Periodo ridotto a {massimo} giorni per non appesantire l'animazione: fino al {fine:%d/%m/%Y}.")
        return inizio, fine
    predefinito = (max(a0, a1 - 1), a1) if passo != "Anno per anno" else (a0, a1)
    anni = st.slider("Anni da animare", a0, a1, predefinito, key=f"anni_{chiave}_{passo}")
    return pd.Timestamp(anni[0], 1, 1), pd.Timestamp(anni[1], 12, 31)
