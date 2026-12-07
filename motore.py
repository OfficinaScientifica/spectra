"""
Motore di SPECTRA: tutto ciò che non riguarda l'interfaccia.

- confini di regioni e province
- periodi di tempo (giorni, settimane, mesi, stagioni, anni)
- dati dimostrativi (inventati ma plausibili)
- calcolo dei dati reali con Google Earth Engine
- lettura e scrittura dei dati precalcolati nella cartella dati/

Questo file non usa Streamlit, così lo può usare anche lo script prepara_dati.py.
"""

from __future__ import annotations

import json
import math
import time
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from moduli import ANNI_NORMALE, INDICATORI

CARTELLA = Path(__file__).parent
FILE_CONFINI = {"Regioni": CARTELLA / "confini" / "regioni.geojson",
                "Province": CARTELLA / "confini" / "province.geojson",
                "Mari": CARTELLA / "confini" / "mari.geojson"}  # zone di mare disegnate a mano, approssimate
CARTELLA_DATI = CARTELLA / "dati"

NOMI_MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]

# Passi temporali: (unità per Earth Engine, quantità, durata di un fotogramma dell'animazione in ms)
PASSI = {
    "Giorno per giorno": ("day", 1, 250),
    "Settimana per settimana": ("day", 7, 450),
    "Mese per mese": ("month", 1, 700),
    "Stagione per stagione": ("month", 1, 1000),  # calcolata dai mesi
    "Anno per anno": ("year", 1, 1200),           # calcolata dai mesi, o annuale per i dati annuali
}
PASSI_BREVI = ("Giorno per giorno", "Settimana per settimana")

STAGIONI = {
    "Tutto l'anno": None,
    "Inverno (dic–feb)": (12, 2),
    "Primavera (mar–mag)": (3, 5),
    "Estate (giu–ago)": (6, 8),
    "Autunno (set–nov)": (9, 11),
}


# ---------------------------------------------------------------------------
# Confini
# ---------------------------------------------------------------------------

_cache_confini: dict = {}


def carica_confini(livello: str) -> dict:
    """Confini ISTAT semplificati (fonte: openpolis/geojson-italy, licenza CC BY)."""
    if livello not in _cache_confini:
        with open(FILE_CONFINI[livello], encoding="utf-8") as f:
            _cache_confini[livello] = json.load(f)
    return _cache_confini[livello]


def centro(geometria: dict) -> tuple[float, float]:
    """Centro approssimato (lat, lon) di un poligono: media dei vertici."""
    punti = []

    def raccogli(c):
        if isinstance(c[0], (int, float)):
            punti.append(c)
        else:
            for x in c:
                raccogli(x)

    raccogli(geometria["coordinates"])
    return (sum(p[1] for p in punti) / len(punti), sum(p[0] for p in punti) / len(punti))


def bersagli(livello_o_luoghi, luoghi: dict | None = None) -> list[dict]:
    """Elenco delle aree su cui calcolare: regioni, province o luoghi (cerchi intorno a un punto)."""
    if livello_o_luoghi == "luoghi":
        return [{"nome": n, "lat": la, "lon": lo, "raggio_km": r} for n, (la, lo, r) in luoghi.items()]
    aree = []
    for f in carica_confini(livello_o_luoghi)["features"]:
        lat, lon = centro(f["geometry"])
        aree.append({"nome": f["properties"]["nome"], "lat": lat, "lon": lon, "geometria": f["geometry"]})
    return aree


# ---------------------------------------------------------------------------
# Periodi
# ---------------------------------------------------------------------------

def ultimo_periodo(ind_id: str) -> pd.Timestamp:
    """Primo giorno dell'ultimo mese (o anno) per cui i dati dovrebbero essere già pubblicati."""
    ind = INDICATORI[ind_id]
    oggi = pd.Timestamp.today().normalize()
    if ind["base"] == "year":  # dati annuali: l'ultimo anno indicato, oppure l'ultimo anno concluso
        return pd.Timestamp(ind["anni"][1] or (oggi.year - 1), 1, 1)
    if ind.get("ritardo", 1) == 0:
        return oggi.replace(day=1)
    return (oggi.replace(day=1) - pd.DateOffset(months=ind["ritardo"])).normalize()


def ultimo_completo(ind_id: str) -> pd.Timestamp:
    """L'ultimo periodo completo: per i dati quasi in tempo reale il mese in corso non conta ancora."""
    ultimo = ultimo_periodo(ind_id)
    oggi = pd.Timestamp.today().normalize()
    if INDICATORI[ind_id]["base"] != "year" and ultimo.year == oggi.year and ultimo.month == oggi.month:
        return ultimo - pd.DateOffset(months=1)
    return ultimo


def anni(ind_id: str) -> tuple[int, int]:
    """Primo e ultimo anno con dati."""
    a0, a1 = INDICATORI[ind_id]["anni"]
    return a0, a1 if a1 is not None else ultimo_periodo(ind_id).year


def disponibili(ind_id: str, inizi: list[pd.Timestamp]) -> list[pd.Timestamp]:
    """Toglie i periodi non ancora pubblicati (per i giorni: fino a ieri)."""
    ultimo = ultimo_periodo(ind_id)
    ieri = pd.Timestamp.today().normalize() - pd.Timedelta(days=1)
    return [t for t in inizi if t <= ultimo and t <= ieri]


def inizi_periodi(inizio: pd.Timestamp, fine: pd.Timestamp, passo: str, base: str = "month") -> list[pd.Timestamp]:
    """Date di inizio dei periodi da calcolare. Stagioni e anni si calcolano dai mesi
    (o dagli anni, per i dati che esistono solo una volta l'anno)."""
    unita, quantita, _ = PASSI[passo]
    if unita == "day":
        return list(pd.date_range(inizio, fine, freq=f"{quantita}D"))
    if base == "year":
        return list(pd.date_range(pd.Timestamp(inizio.year, 1, 1), fine, freq="YS"))
    return list(pd.date_range(inizio.replace(day=1), fine, freq="MS"))


def mesi_del_periodo(anno: int, stagione: str) -> list[pd.Timestamp]:
    mesi = STAGIONI[stagione]
    if mesi is None:
        return list(pd.date_range(f"{anno}-01-01", f"{anno}-12-01", freq="MS"))
    m0, m1 = mesi
    if m0 == 12:  # l'inverno 2023 va da dicembre 2022 a febbraio 2023
        return [pd.Timestamp(anno - 1, 12, 1), pd.Timestamp(anno, 1, 1), pd.Timestamp(anno, 2, 1)]
    return list(pd.date_range(f"{anno}-{m0:02d}-01", f"{anno}-{m1:02d}-01", freq="MS"))


def aggrega(valori: pd.Series, modo: str) -> float:
    """Media o somma dei valori di un periodo (es. le piogge di un anno si sommano)."""
    v = valori.dropna()
    if v.empty:
        return float("nan")
    return float(v.sum() if modo == "somma" else v.mean())


def raggruppa_tempo(dati: pd.DataFrame, passo: str, modo: str, lingua: str = "it") -> pd.DataFrame:
    """Prepara i fotogrammi: un'etichetta leggibile e una data per ogni periodo."""
    from traduzioni import MESI, STAGIONI_EN
    mesi = MESI[lingua]
    d = dati.copy()
    if passo == "Giorno per giorno":
        d["etichetta"] = d["inizio"].apply(lambda t: f"{t.day} {mesi[t.month - 1]} {t.year}")
    elif passo == "Settimana per settimana":
        prefisso = "week of" if lingua == "en" else "settimana del"
        d["etichetta"] = d["inizio"].apply(lambda t: f"{prefisso} {t.day} {mesi[t.month - 1]} {t.year}")
    elif passo == "Mese per mese":
        d["etichetta"] = d["inizio"].apply(lambda t: f"{mesi[t.month - 1]} {t.year}")
    elif passo == "Anno per anno":
        d["anno"] = d["inizio"].dt.year
        d = d.groupby(["nome", "anno"], as_index=False)["valore"].agg(lambda s: aggrega(s, modo))
        d["etichetta"] = d["anno"].astype(str)
        d["inizio"] = [pd.Timestamp(a, 7, 1) for a in d["anno"]]
    else:
        nomi = {12: "inverno", 1: "inverno", 2: "inverno", 3: "primavera", 4: "primavera", 5: "primavera",
                6: "estate", 7: "estate", 8: "estate", 9: "autunno", 10: "autunno", 11: "autunno"}
        centrale = {"inverno": 1, "primavera": 4, "estate": 7, "autunno": 10}
        d["anno_st"] = d["inizio"].dt.year + (d["inizio"].dt.month == 12).astype(int)
        d["stagione"] = d["inizio"].dt.month.map(nomi)
        d = d[d["anno_st"] <= dati["inizio"].dt.year.max()]  # l'ultimo dicembre resta fuori
        d = d.groupby(["nome", "anno_st", "stagione"], as_index=False)["valore"].agg(lambda s: aggrega(s, modo))
        nome_st = d["stagione"].map(STAGIONI_EN) if lingua == "en" else d["stagione"]
        d["etichetta"] = nome_st + " " + d["anno_st"].astype(str)
        d["inizio"] = [pd.Timestamp(a, centrale[s], 15) for a, s in zip(d["anno_st"], d["stagione"])]
    return d[["nome", "etichetta", "inizio", "valore"]]


def soglie_colori(valori: pd.Series, metodo: str, classi: int) -> list[float]:
    """Limiti delle classi di colore (quantili o intervalli uguali)."""
    v = valori.dropna()
    if metodo.startswith("Quantili"):
        limiti = list(np.unique(np.quantile(v, np.linspace(0, 1, classi + 1))))
    else:
        limiti = list(np.linspace(v.min(), v.max(), classi + 1))
    if len(limiti) < 3:  # valori quasi tutti uguali
        limiti = list(np.linspace(v.min() - 1e-9, v.max() + 1e-9, 3))
    limiti[0] -= abs(limiti[0]) * 1e-9 + 1e-12
    limiti[-1] += abs(limiti[-1]) * 1e-9 + 1e-12
    return limiti


# ---------------------------------------------------------------------------
# Dati dimostrativi
# ---------------------------------------------------------------------------

def valore_demo(ind_id: str, lat: float, lon: float, data: pd.Timestamp, chiave: str,
                rumore_extra: float = 1.0) -> float | None:
    """Un valore inventato ma plausibile per un luogo e una data. None = nessuna misura (nuvole)."""
    d = INDICATORI[ind_id]["demo"]
    rng = np.random.default_rng(zlib.crc32(f"{ind_id}-{chiave}-{lat:.3f}-{lon:.3f}".encode()))
    if rng.random() < d.get("buchi", 0) * rumore_extra:
        return None
    mese = data.month + (data.day - 1) / 30
    stagione = math.cos((mese - d.get("picco", 1)) / 12 * 2 * math.pi)
    geo = d["geo"](lat, lon)
    evento = d.get("eventi", lambda la, lo, t: 1.0)(lat, lon, data)
    trend = d.get("trend", 0) * (data.year - 2019)
    rumore = d.get("rumore", 0.1) * rumore_extra * rng.normal()
    if d.get("modello") == "additivo":  # es. temperature in °C
        valore = d["base"] + geo + d.get("ampiezza", 0) * stagione + trend + rumore + (evento - 1)
    else:
        valore = d["base"] * geo * (1 + d.get("ampiezza", 0) * stagione) * (1 + trend) * evento * (1 + rumore)
    if d.get("minimo") is not None:
        valore = max(valore, d["minimo"])
    if d.get("massimo") is not None:
        valore = min(valore, d["massimo"])
    return valore


def demo(ind_id: str, aree: list[dict], inizi: list[pd.Timestamp], passo: str) -> pd.DataFrame:
    """Valori inventati per ogni area e ogni periodo. Più il periodo è corto, più rumore e più buchi."""
    rumore = {"day": 3.0, "month": 1.0, "year": 1.0}[PASSI[passo][0]]
    if passo == "Settimana per settimana":
        rumore = 1.6
    righe = []
    for t in inizi:
        for a in aree:
            v = valore_demo(ind_id, a["lat"], a["lon"], t, f"{t:%Y-%m-%d}", rumore)
            if v is not None:
                righe.append({"nome": a["nome"], "inizio": t, "valore": v})
    return pd.DataFrame(righe, columns=["nome", "inizio", "valore"])


# ---------------------------------------------------------------------------
# Google Earth Engine
# ---------------------------------------------------------------------------

def inizializza_earth_engine(progetto: str, chiave_json: str | dict | None = None) -> str | None:
    """Collega Earth Engine. Restituisce un messaggio d'errore leggibile, oppure None se va tutto bene.
    Il messaggio non contiene mai la chiave segreta."""
    try:
        import ee
    except ImportError:
        return "manca la libreria earthengine-api (pip install earthengine-api)"
    try:
        if chiave_json:
            info = json.loads(chiave_json) if isinstance(chiave_json, str) else dict(chiave_json)
            credenziali = ee.ServiceAccountCredentials(info.get("client_email"), key_data=json.dumps(info))
            ee.Initialize(credenziali, project=progetto or info.get("project_id"))
        else:
            ee.Initialize(project=progetto)  # sul proprio computer, dopo "earthengine authenticate"
        return None
    except Exception as errore:  # noqa: BLE001
        testo = str(errore)
        if "PRIVATE KEY" in testo or "private_key" in testo:
            testo = "la chiave non è valida: ricopia per intero il contenuto del file JSON"
        return testo[:500]


def calcola_gee(ind_id: str, aree: list[dict], inizi: list[str], unita: str, quantita: int,
                avanzamento=None) -> pd.DataFrame:
    """Media dell'indicatore su ogni area per ogni periodo, calcolata sui server di Earth Engine.
    aree: dizionari con 'nome' e 'geometria' (GeoJSON) oppure 'lat', 'lon', 'raggio_km'.
    Le richieste sono divise in blocchi per restare sotto il limite di 5.000 risultati."""
    import ee

    ind = INDICATORI[ind_id]
    elementi = []
    for a in aree:
        if "geometria" in a:
            geom = ee.Geometry(a["geometria"])
        else:
            geom = ee.Geometry.Point([a["lon"], a["lat"]]).buffer(a["raggio_km"] * 1000)
        elementi.append(ee.Feature(geom, {"nome": a["nome"]}))
    collezione = ee.FeatureCollection(elementi)

    def del_periodo(d):
        inizio = ee.Date(d)
        immagine = ind["immagine"](ee, inizio, inizio.advance(quantita, unita))
        medie = immagine.reduceRegions(collection=collezione, reducer=ee.Reducer.mean(),
                                       scale=ind["scala"], tileScale=4)
        return medie.map(lambda f: ee.Feature(None, {
            "nome": f.get("nome"), "inizio": inizio.format("YYYY-MM-dd"), "valore": f.get("mean"),
        }))

    # Pochi periodi per richiesta: Earth Engine rifiuta troppi calcoli in parallelo
    # ("Too many concurrent aggregations"). In caso di rifiuto si aspetta e si riprova.
    # con poche aree (regioni, mari, luoghi) si possono chiedere più periodi insieme; con le province meno
    per_blocco = max(1, min(6 if len(aree) <= 30 else 3, 4000 // len(aree)))
    righe = []
    blocchi = [inizi[i:i + per_blocco] for i in range(0, len(inizi), per_blocco)]
    for n, blocco in enumerate(blocchi):
        for tentativo in range(5):
            try:
                risultato = ee.FeatureCollection(ee.List(list(blocco)).map(del_periodo)).flatten().getInfo()
                break
            except Exception as e:  # noqa: BLE001
                testo = str(e).lower()
                if tentativo == 4 or not any(k in testo for k in ("concurrent", "too many", "rate", "quota", "timed out")):
                    raise
                time.sleep(2 ** tentativo)
        for f in risultato["features"]:
            p = f["properties"]
            if p.get("valore") is not None:
                righe.append({"nome": p["nome"], "inizio": pd.Timestamp(p["inizio"]), "valore": p["valore"]})
        if avanzamento:
            avanzamento((n + 1) / len(blocchi))
    return pd.DataFrame(righe, columns=["nome", "inizio", "valore"])


def verifica_indicatori() -> list[dict]:
    """Prova ogni indicatore su un solo periodo e su tutte le regioni: serve a scoprire subito
    se un dataset ha cambiato nome o se manca un permesso."""
    risultati = []
    aree = bersagli("Regioni")
    for ind_id, ind in INDICATORI.items():
        anno = min(anni(ind_id)[1], 2024)
        annuale = ind["base"] == "year"
        try:
            d = calcola_gee(ind_id, aree, [f"{anno}-01-01" if annuale else f"{anno}-07-01"],
                            "year" if annuale else "month", 1)
            if d.empty:
                risultati.append(dict(esito="⚠️", indicatore=ind["nome"], id=ind_id,
                                      dettaglio="nessun valore: dataset vuoto in quel periodo?"))
            else:
                risultati.append(dict(esito="✅", indicatore=ind["nome"], id=ind_id,
                                      dettaglio=f"{len(d)} regioni, da {d['valore'].min():.3g} a "
                                                f"{d['valore'].max():.3g} {ind['unita']}"))
        except Exception as e:  # noqa: BLE001
            risultati.append(dict(esito="❌", indicatore=ind["nome"], id=ind_id, dettaglio=str(e)[:300]))
    return risultati


def tessere_mappa_gee(ind_id: str, inizio: str, fine: str) -> str:
    """Indirizzo delle 'mattonelle' di un'immagine media del periodo (per usi futuri)."""
    import ee

    ind = INDICATORI[ind_id]
    immagine = ind["immagine"](ee, ee.Date(inizio), ee.Date(fine))
    return immagine.getMapId({"min": ind["vis"][0], "max": ind["vis"][1]})["tile_fetcher"].url_format


# ---------------------------------------------------------------------------
# Dati precalcolati (cartella dati/)
# ---------------------------------------------------------------------------

def file_dati(ind_id: str, bersaglio: str) -> Path:
    return CARTELLA_DATI / f"{ind_id}__{bersaglio.lower()}.csv"


def leggi_precalcolati(ind_id: str, bersaglio: str) -> pd.DataFrame | None:
    percorso = file_dati(ind_id, bersaglio)
    if not percorso.exists():
        return None
    d = pd.read_csv(percorso, parse_dates=["inizio"])
    return d[["nome", "inizio", "valore"]]


def scrivi_precalcolati(ind_id: str, bersaglio: str, nuovi: pd.DataFrame) -> None:
    """Aggiunge i nuovi valori al file, sostituendo quelli già presenti per gli stessi periodi."""
    CARTELLA_DATI.mkdir(exist_ok=True)
    vecchi = leggi_precalcolati(ind_id, bersaglio)
    if vecchi is not None:
        vecchi = vecchi[~vecchi["inizio"].isin(nuovi["inizio"].unique())]
        nuovi = pd.concat([vecchi, nuovi], ignore_index=True)
    nuovi = nuovi.sort_values(["inizio", "nome"])
    nuovi.to_csv(file_dati(ind_id, bersaglio), index=False, float_format="%.5g", date_format="%Y-%m-%d")


# ---------------------------------------------------------------------------
# Confronto con il "normale" (media dello stesso periodo negli anni di riferimento)
# ---------------------------------------------------------------------------

def periodi_normale(ind_id: str, inizi: list[pd.Timestamp]) -> dict[int, list[pd.Timestamp]]:
    """Per ogni anno di riferimento, gli stessi mesi (o lo stesso anno) del periodo scelto, spostati in quell'anno.
    Es. estate 2024 → estate 2019, 2020, … 2023."""
    a0 = max(ANNI_NORMALE[0], anni(ind_id)[0])
    riferimento = max(t.year for t in inizi)
    risultato = {}
    for anno in range(a0, ANNI_NORMALE[1] + 1):
        spostamento = riferimento - anno
        risultato[anno] = [t.replace(year=t.year - spostamento) for t in inizi]
    return risultato


def normale(dati: pd.DataFrame, periodi: dict[int, list[pd.Timestamp]], modo: str) -> pd.Series:
    """Valore normale per ogni area: il periodo aggregato (media o somma) in ogni anno di riferimento,
    poi la media tra gli anni. Serve almeno la metà degli anni con dati."""
    per_anno = []
    for anno, inizi in periodi.items():
        d = dati[dati["inizio"].isin(inizi)]
        if not d.empty:
            per_anno.append(d.groupby("nome")["valore"].agg(lambda s: aggrega(s, modo)).rename(anno))
    if not per_anno:
        return pd.Series(dtype=float)
    tabella = pd.concat(per_anno, axis=1)
    minimo = max(1, len(periodi) // 2)
    return tabella.mean(axis=1).where(tabella.notna().sum(axis=1) >= minimo)


def anomalia(valori: pd.Series, normali: pd.Series, tipo: str) -> pd.Series:
    """Differenza dal normale: in percentuale o nella stessa unità di misura."""
    normali = normali.reindex(valori.index)
    if tipo == "%":
        return (valori / normali.where(normali.abs() > 1e-9) - 1) * 100
    return valori - normali


def soglie_simmetriche(valori: pd.Series, classi: int) -> list[float]:
    """Classi simmetriche intorno allo zero, per le mappe di differenza dal normale."""
    v = valori.dropna()
    massimo = float(np.nanquantile(v.abs(), 0.95)) if not v.empty else 1.0
    massimo = massimo if massimo > 0 else 1.0
    classi = classi + (classi % 2)  # numero pari: lo zero cade sempre su un confine
    return list(np.linspace(-massimo, massimo, classi + 1))
