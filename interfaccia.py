"""
Interfaccia di SPECTRA: grafici, mappe e pagina di ogni modulo.
"""

from __future__ import annotations

import math
from datetime import date, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import motore as m
from moduli import INDICATORI

INCHIOSTRO, ACCENTO = "#1a1a1a", "#c0392b"
# sfondo neutro: non serve scaricare cartine, i colori delle aree sono il contenuto
VISTA_ITALIA = dict(style="white-bg", center=dict(lat=41.9, lon=12.5), zoom=4.7)


# ---------------------------------------------------------------------------
# Accesso ai dati: dimostrativi, precalcolati o calcolati al momento
# ---------------------------------------------------------------------------

def reale() -> bool:
    return st.session_state.get("modalita", "").startswith("Dati reali")


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def _calcola_gee(ind_id: str, bersaglio: str, chiavi_luoghi: tuple, inizi: tuple, unita: str, quantita: int,
                 progetto: str) -> pd.DataFrame:
    from moduli import MODULI
    luoghi = {}
    for mod in MODULI:
        luoghi.update(mod["luoghi"])
    luoghi = {k: luoghi[k] for k in chiavi_luoghi}
    return m.calcola_gee(ind_id, m.bersagli(bersaglio, luoghi), list(inizi), unita, quantita)


@st.cache_data(show_spinner=False)
def _precalcolati(ind_id: str, bersaglio: str):
    return m.leggi_precalcolati(ind_id, bersaglio)


def ottieni(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], passo: str, luoghi: dict | None = None) -> pd.DataFrame:
    """Valori dell'indicatore per ogni area (o luogo) e periodo.
    Dimostrativa: inventati. Reale: prima i file precalcolati, poi Earth Engine per ciò che manca."""
    luoghi = luoghi or {}
    inizi = m.disponibili(ind_id, inizi)
    if not inizi or (bersaglio == "luoghi" and not luoghi):
        return pd.DataFrame(columns=["nome", "inizio", "valore"])
    aree = m.bersagli(bersaglio, luoghi)
    if not reale():
        return m.demo(ind_id, aree, inizi, passo)

    unita, quantita, _ = m.PASSI[passo]
    if INDICATORI[ind_id]["base"] == "year":
        unita, quantita = "year", 1
    elif passo not in m.PASSI_BREVI:
        unita, quantita = "month", 1
    nomi = {a["nome"] for a in aree}
    trovati = pd.DataFrame(columns=["nome", "inizio", "valore"])
    mancanti = list(inizi)
    if passo not in m.PASSI_BREVI:
        file = _precalcolati(ind_id, "luoghi" if bersaglio == "luoghi" else bersaglio)
        if file is not None:
            trovati = file[file["inizio"].isin(inizi) & file["nome"].isin(nomi)]
            presenti = set(trovati["inizio"])
            mancanti = [t for t in inizi if t not in presenti]
    if mancanti:
        if not st.session_state.get("ee_pronto"):
            if trovati.empty:
                raise RuntimeError("questo periodo non è ancora nei dati precalcolati e Earth Engine non è collegato")
            st.caption(f"Mostro solo i periodi già precalcolati: ne mancano {len(mancanti)} su {len(inizi)}.")
            return trovati
        calcolati = _calcola_gee(ind_id, bersaglio, tuple(sorted(luoghi)), tuple(t.strftime("%Y-%m-%d") for t in mancanti),
                                 unita, quantita, st.session_state.get("progetto", ""))
        trovati = pd.concat([trovati, calcolati], ignore_index=True)
    return trovati


# ---------------------------------------------------------------------------
# Mappe
# ---------------------------------------------------------------------------

def scala_a_livelli(nome_palette: str, classi: int) -> list:
    """Scala di colori 'a gradini': un colore pieno per ogni classe, tutte della stessa altezza."""
    base = getattr(px.colors.sequential, nome_palette, px.colors.sequential.YlOrRd)
    colori = px.colors.sample_colorscale(base, [i / max(classi - 1, 1) for i in range(classi)])
    scala = []
    for i, colore in enumerate(colori):
        scala += [[i / classi, colore], [(i + 1) / classi, colore]]
    return scala


def _livelli(valori: pd.Series, limiti: list[float]) -> np.ndarray:
    classi = len(limiti) - 1
    livelli = np.clip(np.digitize(valori, limiti[1:-1]), 0, classi - 1).astype(float)
    livelli[valori.isna().to_numpy()] = np.nan
    return livelli


def _fmt(x: float) -> str:
    return f"{x:,.2f}" if abs(x) < 10 else f"{x:,.1f}"


def _strato(confini: dict, nomi: list, valori: pd.Series, ind: dict, limiti: list[float], **colorbar):
    classi = len(limiti) - 1
    return go.Choroplethmap(
        geojson=confini, locations=nomi, featureidkey="properties.nome",
        z=_livelli(valori, limiti), zmin=-0.5, zmax=classi - 0.5,
        colorscale=scala_a_livelli(ind["palette"], classi),
        customdata=valori.to_numpy(), marker_line_width=0.5, marker_line_color="white", marker_opacity=0.9,
        colorbar=dict(title=ind["unita"], tickvals=[i - 0.5 for i in range(classi + 1)],
                      ticktext=[_fmt(x) for x in limiti], **colorbar),
        hovertemplate="<b>%{location}</b><br>%{customdata:,.2f} " + ind["unita"] + "<extra></extra>",
    )


def figura_statica(confini: dict, valori: pd.DataFrame, ind: dict, limiti: list[float]) -> go.Figure:
    nomi = [f["properties"]["nome"] for f in confini["features"]]
    serie = valori.set_index("nome")["valore"].reindex(nomi)
    figura = go.Figure(data=[_strato(confini, nomi, serie, ind, limiti, len=0.8)])
    figura.update_layout(map=VISTA_ITALIA, height=640, margin=dict(l=0, r=0, t=10, b=0))
    return figura


def figura_animata(confini: dict, fotogrammi: pd.DataFrame, ind: dict, limiti: list[float], durata_ms: int) -> go.Figure:
    """Mappa animata con cursore, pulsante ▶, etichetta grande del periodo e, sotto, la media di tutte
    le aree con un punto rosso che avanza. Stessa scala di colori per tutti i fotogrammi."""
    nomi = [f["properties"]["nome"] for f in confini["features"]]
    tabella = fotogrammi.pivot_table(index="nome", columns="etichetta", values="valore").reindex(nomi)
    ordine = fotogrammi.drop_duplicates("etichetta").sort_values("inizio")[["etichetta", "inizio"]]
    etichette = ordine["etichetta"].tolist()
    giorni = ordine["inizio"].tolist()
    media = tabella.mean()[etichette]
    ogni = max(1, math.ceil(len(etichette) / 6))
    lungo = (giorni[-1] - giorni[0]).days > 120

    annuale = len(giorni) > 1 and (giorni[1] - giorni[0]).days > 300

    def corta(d):
        if annuale:
            return str(d.year)
        return f"{m.NOMI_MESI[d.month - 1]} {d.year}" if lungo else f"{d.day} {m.NOMI_MESI[d.month - 1]}"

    def titolo(e):  # i fotogrammi sostituiscono tutte le annotazioni: la didascalia va qui
        return [
            dict(text=f"<b>{e}</b>", x=0.01, y=0.995, xref="paper", yref="paper", xanchor="left", yanchor="top",
                 showarrow=False, font=dict(size=24, color=INCHIOSTRO), bgcolor="rgba(255,255,255,0.85)", borderpad=6),
            dict(text="Media di tutte le aree · il punto rosso è il periodo mostrato", x=0, y=0.215, xref="paper",
                 yref="paper", xanchor="left", showarrow=False, font=dict(size=12, color="#555")),
        ]

    figura = make_subplots(rows=2, cols=1, row_heights=[0.8, 0.2], vertical_spacing=0.06,
                           specs=[[{"type": "map"}], [{"type": "xy"}]])
    figura.add_trace(_strato(confini, nomi, tabella[etichette[0]], ind, limiti, len=0.62, y=0.62,
                             title_font=dict(color=INCHIOSTRO), tickfont=dict(color=INCHIOSTRO)), row=1, col=1)
    figura.add_trace(go.Scatter(x=giorni, y=media.values, mode="lines", line=dict(color="#7f8c8d", width=2),
                                hovertemplate="%{y:,.2f}<extra></extra>"), row=2, col=1)
    figura.add_trace(go.Scatter(x=[giorni[0]], y=[media.iloc[0]], mode="markers",
                                marker=dict(size=13, color=ACCENTO, line=dict(color="white", width=2)),
                                hoverinfo="skip"), row=2, col=1)
    figura.frames = [
        go.Frame(name=e, traces=[0, 2], layout=dict(annotations=titolo(e)),
                 data=[go.Choroplethmap(z=_livelli(tabella[e], limiti), customdata=tabella[e].to_numpy()),
                       go.Scatter(x=[d], y=[media[e]])])
        for e, d in zip(etichette, giorni)
    ]
    figura.update_layout(
        map=VISTA_ITALIA, height=860, showlegend=False, annotations=titolo(etichette[0]),
        paper_bgcolor="white", plot_bgcolor="white", font=dict(color=INCHIOSTRO, size=13),
        margin=dict(l=70, r=10, t=10, b=120),
        updatemenus=[dict(
            type="buttons", direction="left", x=0.0, y=-0.05, xanchor="left", yanchor="top", showactive=False,
            bgcolor="#f2f2f2", bordercolor="#999", font=dict(color=INCHIOSTRO, size=14),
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
            bgcolor="#dddddd", activebgcolor=ACCENTO, bordercolor="#999",
            font=dict(color=INCHIOSTRO, size=11), tickcolor="#666", currentvalue=dict(visible=False),
            steps=[dict(label=corta(d) if i % ogni == 0 else "", method="animate",
                        args=[[e], {"frame": {"duration": 0, "redraw": True}, "mode": "immediate"}])
                   for i, (e, d) in enumerate(zip(etichette, giorni))],
        )],
    )
    tacche = giorni[::ogni]
    figura.update_yaxes(title_text=ind["unita"], row=2, col=1, gridcolor="#e5e5e5", color=INCHIOSTRO)
    figura.update_xaxes(row=2, col=1, gridcolor="#e5e5e5", color=INCHIOSTRO,
                        tickvals=tacche, ticktext=[corta(d) for d in tacche])
    return figura


# ---------------------------------------------------------------------------
# Pagina di un modulo
# ---------------------------------------------------------------------------

def _scegli_periodo_animazione(ind_id: str, ind: dict, passo: str, chiave: str) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    a0, a1 = m.anni(ind_id)
    limiti_passo = {"Giorno per giorno": 92, "Settimana per settimana": 730}
    if passo in limiti_passo:
        oggi = date.today()
        predefinito = {"Giorno per giorno": (oggi - timedelta(days=60), oggi - timedelta(days=2)),
                       "Settimana per settimana": (oggi - timedelta(days=365), oggi - timedelta(days=2))}[passo]
        scelta = st.date_input("Dal … al …", value=predefinito, min_value=date(2018, 7, 1),
                               max_value=date.today(), format="DD/MM/YYYY", key=f"date_{chiave}")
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


def pagina_modulo(modulo: dict) -> None:
    st.title(f"{modulo['icona']} {modulo['titolo']}")
    st.markdown(modulo["descrizione"])
    if not reale():
        st.warning("Modalità dimostrativa: i valori sono **inventati** e servono solo a provare l'interfaccia.")

    nomi_ind = {INDICATORI[i]["nome"]: i for i in modulo["indicatori"]}
    if len(nomi_ind) > 1:
        scelto = st.segmented_control("Indicatore", list(nomi_ind), default=list(nomi_ind)[0],
                                      key=f"ind_{modulo['id']}") or list(nomi_ind)[0]
    else:
        scelto = list(nomi_ind)[0]
    ind_id = nomi_ind[scelto]
    ind = INDICATORI[ind_id]
    chiave = f"{modulo['id']}_{ind_id}"
    a0, a1 = m.anni(ind_id)

    scheda_mappa, scheda_tempo, scheda_info = st.tabs(["🗺️ Mappa dell'Italia", "📈 Luoghi nel tempo", "📖 Cosa stai guardando"])

    # ------------------------------------------------------------- mappa
    with scheda_mappa:
        c1, c2, c3, c4 = st.columns(4)
        livello = c1.radio("Suddivisione", ["Regioni", "Province"], horizontal=True, key=f"liv_{chiave}")
        anno = c2.selectbox("Anno", list(range(a1, a0 - 1, -1)), key=f"anno_{chiave}")
        annuale = ind["base"] == "year"
        stagione = "Tutto l'anno" if annuale else c3.selectbox("Periodo dell'anno", list(m.STAGIONI), key=f"st_{chiave}")
        metodo = c4.radio("Classi di colore", ["Quantili", "Intervalli uguali"], horizontal=True, key=f"met_{chiave}",
                          help="Quantili: ogni colore ha lo stesso numero di aree. "
                               "Intervalli uguali: ogni colore copre la stessa fascia di valori.")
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
            st.error("Nessun dato per questa scelta: prova un altro periodo.")
        else:
            limiti = m.soglie_colori(valori["valore"], metodo, classi)
            col_mappa, col_classifica = st.columns([3, 1])
            with col_mappa:
                st.plotly_chart(figura_statica(m.carica_confini(livello), valori, ind, limiti), width="stretch")
                periodo = str(anno) if stagione == "Tutto l'anno" else f"{stagione.split(' (')[0].lower()} {anno}"
                somma = " (somma dei mesi)" if ind["modo"] == "somma" and not annuale else ""
                st.caption(f"{ind['nome']} · {periodo}{somma}. Passa il mouse su un'area per leggere il valore. "
                           f"Aree senza colore = nessun dato. Fonte: {ind['fonte']}.")
                ultimo = m.ultimo_periodo(ind_id)
                if not annuale and max(inizi) >= ultimo:
                    st.caption(f"⏳ Periodo non ancora completo: i dati arrivano fino a "
                               f"{m.NOMI_MESI[ultimo.month - 1]} {ultimo.year}"
                               f"{' (mese in corso compreso)' if ind.get('ritardo', 1) == 0 else ''}.")
            with col_classifica:
                ordinati = valori.dropna().sort_values("valore", ascending=False)
                st.markdown(f"**Valori più alti** ({ind['unita']})")
                st.dataframe(ordinati.head(5).set_index("nome").round(2), width="stretch")
                st.markdown("**Valori più bassi**")
                st.dataframe(ordinati.tail(5).iloc[::-1].set_index("nome").round(2), width="stretch")
                st.download_button("Scarica CSV", ordinati.round(4).to_csv(index=False).encode("utf-8"),
                                   file_name=f"spectra_{ind_id}_{livello.lower()}_{anno}.csv", mime="text/csv",
                                   key=f"csv_{chiave}")

        st.markdown("### Evoluzione nel tempo")
        st.caption("Premi ▶ Avvia o trascina il cursore: la data in alto e il punto rosso sul grafico mostrano "
                   "a che punto sei. La scala dei colori è la stessa per tutto il periodo.")
        passi = ind["passi"]
        a, b = st.columns([1, 2])
        with a:
            predefinito = "Settimana per settimana" if "Settimana per settimana" in passi else passi[0]
            passo = st.selectbox("Passo dell'animazione", passi, index=passi.index(predefinito), key=f"passo_{chiave}")
        with b:
            periodo_anim = _scegli_periodo_animazione(ind_id, ind, passo, chiave)
        if passo == "Giorno per giorno":
            st.caption("Un singolo giorno ha molti buchi: con nuvole o neve il satellite non misura.")
        if periodo_anim is not None:
            inizi_anim = m.inizi_periodi(*periodo_anim, passo, ind["base"])
            try:
                with st.spinner(f"Preparazione di {len(inizi_anim)} periodi…"):
                    dati_anim = ottieni(ind_id, livello, inizi_anim, passo)
            except Exception as e:  # noqa: BLE001
                st.error(f"Errore nel calcolo: {e}")
                dati_anim = pd.DataFrame()
            if dati_anim.empty:
                st.error("Nessun dato per l'animazione in questo periodo.")
            else:
                fotogrammi = m.raggruppa_tempo(dati_anim, passo, ind["modo"])
                limiti_anim = m.soglie_colori(fotogrammi["valore"], metodo, classi)
                st.plotly_chart(figura_animata(m.carica_confini(livello), fotogrammi, ind, limiti_anim,
                                               m.PASSI[passo][2]), width="stretch", theme=None)

    # ------------------------------------------------------------- luoghi nel tempo
    with scheda_tempo:
        luoghi = modulo["luoghi"]
        c1, c2 = st.columns([2, 1])
        scelti = c1.multiselect("Luoghi da confrontare", list(luoghi), default=list(luoghi)[:2], key=f"luo_{chiave}")
        anni = c2.slider("Anni", a0, a1, (a0, a1), key=f"anniluo_{chiave}")
        if not scelti:
            st.info("Scegli almeno un luogo.")
        else:
            passo_luoghi = "Anno per anno" if ind["base"] == "year" else "Mese per mese"
            inizi_l = m.inizi_periodi(pd.Timestamp(anni[0], 1, 1), pd.Timestamp(anni[1], 12, 31), passo_luoghi, ind["base"])
            try:
                with st.spinner("Calcolo in corso…"):
                    serie = ottieni(ind_id, "luoghi", inizi_l, passo_luoghi, {k: luoghi[k] for k in scelti})
            except Exception as e:  # noqa: BLE001
                st.error(f"Errore nel calcolo: {e}")
                serie = pd.DataFrame()
            if serie.empty:
                st.error("Nessun dato disponibile per questa scelta.")
            else:
                principale = serie[serie["nome"] == scelti[0]].copy()
                k1, k2, k3 = st.columns(3)
                k1.metric(f"Media · {scelti[0]}", f"{_fmt(principale['valore'].mean())} {ind['unita']}")
                if not principale.empty:
                    alto = principale.loc[principale["valore"].idxmax()]
                    basso = principale.loc[principale["valore"].idxmin()]
                    fmt_t = (lambda t: str(t.year)) if ind["base"] == "year" else (lambda t: f"{m.NOMI_MESI[t.month - 1]} {t.year}")
                    k2.metric(f"Valore più alto · {fmt_t(alto['inizio'])}", f"{_fmt(alto['valore'])} {ind['unita']}")
                    k3.metric(f"Valore più basso · {fmt_t(basso['inizio'])}", f"{_fmt(basso['valore'])} {ind['unita']}")
                grafico = px.line(serie.sort_values("inizio"), x="inizio", y="valore", color="nome", markers=True,
                                  labels={"inizio": "", "valore": ind["unita"], "nome": ""})
                grafico.update_layout(height=440, legend=dict(orientation="h", y=1.1), margin=dict(l=10, r=10, t=30, b=10))
                st.plotly_chart(grafico, width="stretch")
                raggi = ", ".join(f"{k} {luoghi[k][2]} km" for k in scelti)
                st.caption(f"Media su un cerchio intorno a ogni luogo (raggio: {raggi}). Fonte: {ind['fonte']}.")
                with st.expander("Tabella dei dati"):
                    tabella = serie.pivot_table(index="inizio", columns="nome", values="valore").round(3)
                    tabella.index = tabella.index.strftime("%Y" if ind["base"] == "year" else "%Y-%m")
                    st.dataframe(tabella, width="stretch")
                    st.download_button("Scarica CSV", tabella.to_csv().encode("utf-8"),
                                       file_name=f"spectra_{ind_id}_luoghi.csv", mime="text/csv", key=f"csvl_{chiave}")

    # ------------------------------------------------------------- spiegazione
    with scheda_info:
        st.markdown(f"#### {ind['nome']}")
        st.markdown(ind["spiegazione"])
        st.caption(f"Fonte dei dati: {ind['fonte']}. Unità: {ind['unita']}. Anni disponibili nell'app: {a0}–{a1}.")
