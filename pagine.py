"""
Pagine speciali di SPECTRA: la carta d'identità ambientale del comune e il kit per le scuole.
"""

from __future__ import annotations

import html
from urllib.parse import quote

import pandas as pd
import streamlit as st

import esporta
import motore as m
from interfaccia import (AMBRA, ACCENTO, MESSAGGIO_COMUNI, comuni, etichetta, figura_linee, fmt, hero, kpi, mese, nome_ind, normali,
                         ottieni, reale, t, testo_modulo, testo_storia, unita, valori_aggregati, variazione_html, lingua)
from moduli import INDICATORI, MODULI, STORIE

PANORAMICA = ["aria_no2", "aria_pm25", "calore_aria", "acqua_pioggia", "foreste_ndvi", "luci_notte"]


# ---------------------------------------------------------------------------
# Carta d'identità ambientale del comune
# ---------------------------------------------------------------------------

def _scheda_indicatore(ind_id: str, comune: str, luogo: tuple) -> dict | None:
    """Ultimo dato del comune, confronto con il normale e con l'Italia, serie degli ultimi 24 mesi (o 6 anni)."""
    ind = INDICATORI[ind_id]
    annuale = ind["base"] == "year"
    ultimo = m.ultimo_completo(ind_id)
    if annuale:
        inizi = list(pd.date_range(pd.Timestamp(ultimo.year - 5, 1, 1), ultimo, freq="YS"))
    else:
        inizi = list(pd.date_range(ultimo - pd.DateOffset(months=23), ultimo, freq="MS"))
    luoghi = {comune: luogo}
    passo = "Anno per anno" if annuale else "Mese per mese"
    serie = ottieni(ind_id, "luoghi", inizi, passo, luoghi)
    if serie.empty:
        return None
    serie = serie.sort_values("inizio")
    recente = serie.iloc[-1]
    quando = pd.Timestamp(recente["inizio"])
    norm = normali(ind_id, "luoghi", [quando], luoghi)
    valore_norm = norm.get(comune, float("nan")) if not norm.empty else float("nan")
    if ind["anomalia"] == "%" and valore_norm and not pd.isna(valore_norm):
        diff = (recente["valore"] / valore_norm - 1) * 100
    else:
        diff = recente["valore"] - valore_norm
    italia = valori_aggregati(ind_id, ind["livelli"][0], [quando])
    return dict(ind_id=ind_id, serie=serie, valore=recente["valore"], quando=quando, diff=diff,
                italia=italia.mean() if not italia.empty else float("nan"))


def pagina_comune() -> None:
    elenco = comuni()
    if not elenco:
        st.error(MESSAGGIO_COMUNI)
        return
    nomi = sorted(elenco)
    dal_link = st.query_params.get("nome")
    predefinito = dal_link if dal_link in elenco else None

    hero(t("Carta d'identità ambientale"),
         t("La carta d'identità ambientale di ogni comune, da condividere"), ["7.896", "SPECTRA"], icona="🏘️",
         compatto=True)
    c1, c2, c3 = st.columns([2.2, 1, 2])
    comune = c1.selectbox(t("Cerca il tuo comune"), nomi, index=nomi.index(predefinito) if predefinito else None,
                          placeholder=t("Scrivi il nome di un comune…"), key="comune_scelto")
    raggio = c2.slider(t("Raggio intorno al comune (km)"), 2, 30, 10, key="comune_raggio")
    temi = ["panoramica"] + [mod["id"] for mod in MODULI]
    tema = c3.segmented_control(t("Tema"), temi, default="panoramica", key="comune_tema",
                                format_func=lambda x: t("Panoramica") if x == "panoramica"
                                else next(f"{mod['icona']} {testo_modulo(mod, 'nome')}" for mod in MODULI if mod["id"] == x)
                                ) or "panoramica"
    if not comune:
        st.info(t("Scegli un comune per vedere la sua carta d'identità ambientale."))
        return
    if st.query_params.get("nome") != comune:
        st.query_params["nome"] = comune

    lat, lon, regione = elenco[comune]
    indicatori = PANORAMICA if tema == "panoramica" else next(mod["indicatori"] for mod in MODULI if mod["id"] == tema)
    if tema == "mare" or "mare_temperatura" in indicatori:
        indicatori = [i for i in indicatori if i != "mare_temperatura"]
        if tema == "mare":
            st.info("🌊 " + ("Per il mare usa la sezione Mare: la temperatura si misura sull'acqua, non sui comuni."
                             if lingua() == "it" else "For the sea use the Sea section: temperature is measured over water."))
            return

    st.markdown(f'<div class="spectra-sezione">{comune} · {regione}</div>', unsafe_allow_html=True)
    if reale():
        st.caption(t("La prima volta i dati reali di un comune richiedono uno o due minuti, poi restano in memoria."))

    schede = []
    barra = st.progress(0.0) if len(indicatori) > 1 else None
    for n, ind_id in enumerate(indicatori):
        try:
            scheda = _scheda_indicatore(ind_id, comune, (lat, lon, raggio))
        except Exception as e:  # noqa: BLE001
            st.caption(f"{nome_ind(ind_id)}: {t('Errore nel calcolo')} ({e})")
            scheda = None
        if scheda:
            schede.append(scheda)
        if barra:
            barra.progress((n + 1) / len(indicatori))
    if barra:
        barra.empty()

    righe_immagine = []
    for scheda in schede:
        ind_id = scheda["ind_id"]
        ind = INDICATORI[ind_id]
        u = unita(ind)
        quando = str(scheda["quando"].year) if ind["base"] == "year" else mese(scheda["quando"])
        with st.container(border=True):
            a, b, c, d = st.columns([1.3, 1, 1, 2.2], vertical_alignment="center")
            a.markdown(kpi(nome_ind(ind_id), f"{fmt(scheda['valore'])}", f"{u} · {quando}"), unsafe_allow_html=True)
            b.markdown(kpi(t("Rispetto al normale"), variazione_html(scheda["diff"], ind["anomalia"], u),
                           f"{m.ANNI_NORMALE[0]}–{m.ANNI_NORMALE[1]}"), unsafe_allow_html=True)
            c.markdown(kpi(t("Italia"), fmt(scheda["italia"]), u), unsafe_allow_html=True)
            with d:
                etichetta(t("Ultimi 24 mesi") if ind["base"] != "year" else t("Anni"))
                st.plotly_chart(figura_linee(scheda["serie"], u, altezza=130, legenda=False), width="stretch",
                                theme=None, key=f"spark_{ind_id}")
        diff = scheda["diff"]
        if pd.isna(diff):
            confronto, colore = "", ACCENTO
        else:
            quantita = f"{fmt(abs(diff))}%" if ind["anomalia"] == "%" else f"{fmt(abs(diff))} {u}"
            confronto = f"{'▲' if diff > 0 else '▼'} {quantita} {t('sul normale')}"
            colore = "#FF7A90" if diff > 0 else ACCENTO
        righe_immagine.append(dict(nome=nome_ind(ind_id), valore=f"{fmt(scheda['valore'])} {u}", nota=quando,
                                   confronto=confronto, colore_confronto=colore))

    st.caption(t("Ogni valore è la media su un cerchio intorno al comune; «Italia» è la media delle regioni."))
    if not schede:
        return

    c1, c2 = st.columns(2)
    with c1.container(border=True):
        etichetta(t("🔗 Link da condividere"))
        try:
            host = st.context.headers.get("host", "")
        except Exception:  # noqa: BLE001
            host = ""
        indirizzo = f"https://{host}/comune?nome={quote(comune)}" if host else f"/comune?nome={quote(comune)}"
        st.code(indirizzo, language=None)
    with c2.container(border=True):
        sotto = f"{regione} · {t('cerchio di')} {raggio} km · {t('ultimi dati disponibili')}"
        png = esporta.immagine_carta(comune, sotto, righe_immagine[:7])
        st.download_button(t("⬇️ Scarica la carta (immagine)"), png, file_name=f"spectra_{comune}.png",
                           mime="image/png", type="primary", use_container_width=True)
        with st.expander("👁️"):
            st.image(png)


# ---------------------------------------------------------------------------
# Kit per le scuole
# ---------------------------------------------------------------------------

def _scheda_html(modulo: dict, storia: dict) -> str:
    s = storia["scuola"]
    e = html.escape
    domande = "".join(f"<li>{e(x)}</li>" for x in s["domande"])
    attivita = "".join(f"<li>{e(x)}</li>" for x in s["attivita"])
    return f"""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>{e(storia['titolo'])} · SPECTRA</title>
<style>body{{font-family:Georgia,serif;max-width:720px;margin:40px auto;color:#1a1a1a;line-height:1.5}}
h1{{font-family:Helvetica,Arial,sans-serif;margin-bottom:4px}} .meta{{color:#555;font-family:Helvetica,Arial,sans-serif}}
h2{{font-family:Helvetica,Arial,sans-serif;font-size:1.1rem;border-bottom:2px solid #3DDCFF;padding-bottom:2px;margin-top:28px}}
.storia{{background:#eef9fc;border-left:4px solid #3DDCFF;padding:10px 14px}} footer{{margin-top:40px;color:#777;font-size:.85rem}}
.righe li{{margin-bottom:14px}} .spazio{{border-bottom:1px solid #bbb;height:28px}}</style></head><body>
<div class="meta">SPECTRA · {e(modulo['icona'])} {e(modulo['nome'])} · Scheda didattica</div>
<h1>{e(storia['titolo'])}</h1>
<div class="meta">Età: {e(s['eta'])} · Durata: {e(s['durata'])} · Materie: {e(s['materie'])}</div>
<h2>La storia</h2><div class="storia">{e(storia['testo'])}</div>
<h2>Obiettivi</h2><p>{e(s['obiettivi'])}</p>
<h2>Domande guida</h2><ol class="righe">{domande}</ol>
<h2>Attività con la mappa</h2><ol>{attivita}</ol>
<h2>Le mie osservazioni</h2><div class="spazio"></div><div class="spazio"></div><div class="spazio"></div><div class="spazio"></div>
<footer>Sezione «{e(modulo['nome'])}» di SPECTRA, indicatore «{e(INDICATORI[storia['indicatore']]['nome'])}»,
anno {storia['anno']}, periodo «{e(storia['stagione'])}». Fonte dei dati: {e(INDICATORI[storia['indicatore']]['fonte'])}.
SPECTRA · un progetto Officina Scientifica.</footer></body></html>"""


def pagina_scuola(pagine_moduli: dict) -> None:
    hero(t("Per la scuola"), t("Schede pronte per la classe: ogni storia diventa una lezione di scienze, geografia o "
                               "educazione civica, con domande guida e attività da fare con la mappa."),
         ["11–18", f"{sum(len(v) for v in STORIE.values())} schede"], icona="🎒", compatto=True)
    if lingua() == "en":
        st.caption(t("Le schede sono in italiano."))
    for modulo in MODULI:
        storie = STORIE.get(modulo["id"], [])
        if not storie:
            continue
        st.markdown(f'<div class="spectra-sezione">{modulo["icona"]} {testo_modulo(modulo, "nome")}</div>',
                    unsafe_allow_html=True)
        for storia in storie:
            s = storia["scuola"]
            with st.expander(f"**{testo_storia(storia, 'titolo')}** · {s['eta']} · {s['durata']}"):
                st.markdown(f'<div class="spectra-storia">{testo_storia(storia, "testo")}</div>', unsafe_allow_html=True)
                st.markdown(f"**{t('Materie')}:** {s['materie']}  \n**{t('Obiettivi')}:** {s['obiettivi']}")
                a, b = st.columns(2)
                a.markdown(f"**{t('Domande guida')}**\n" + "\n".join(f"1. {x}" for x in s["domande"]))
                b.markdown(f"**{t('Attività')}**\n" + "\n".join(f"1. {x}" for x in s["attivita"]))
                c1, c2 = st.columns(2)
                if c1.button(t("🗺️ Apri la mappa"), key=f"scuola_{storia['titolo']}", type="primary",
                             use_container_width=True):
                    from interfaccia import applica_storia
                    applica_storia(modulo["id"], storia)
                    st.switch_page(pagine_moduli[modulo["id"]])
                c2.download_button(t("⬇️ Scarica la scheda (da stampare)"), _scheda_html(modulo, storia).encode("utf-8"),
                                   file_name=f"SPECTRA_scheda_{storia['titolo'].replace(' ', '_')}.html",
                                   mime="text/html", key=f"scheda_{storia['titolo']}", use_container_width=True)
