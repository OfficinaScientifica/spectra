"""
SPECTRA
Satellite Platform for Environmental Chemistry, Tracking and Regional Analysis
un progetto Officina Scientifica

Web app che mostra i gas in atmosfera sopra l'Italia misurati dal satellite
Copernicus Sentinel-5P (strumento TROPOMI).

Due modalità:
- Dimostrativa: dati di esempio generati al computer, per provare l'interfaccia.
- Earth Engine: dati reali Sentinel-5P letti da Google Earth Engine.

Avvio:  streamlit run app.py
"""

import json
from pathlib import Path
import math
import zlib

import folium
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

# ---------------------------------------------------------------------------
# Configurazione
# ---------------------------------------------------------------------------

st.set_page_config(page_title="SPECTRA", page_icon="🛰️", layout="wide")

CITTA = {
    "Milano": (45.4642, 9.1900),
    "Torino": (45.0703, 7.6869),
    "Venezia – Porto Marghera": (45.4790, 12.2400),
    "Bologna": (44.4949, 11.3426),
    "Genova": (44.4056, 8.9463),
    "Firenze": (43.7696, 11.2558),
    "Roma": (41.9028, 12.4964),
    "Napoli": (40.8518, 14.2681),
    "Bari": (41.1171, 16.8719),
    "Taranto": (40.4644, 17.2470),
    "Palermo": (38.1157, 13.3615),
    "Etna": (37.7510, 14.9934),
}

# Per ogni gas: collezione Earth Engine, banda, fattore e unità di misura per la
# visualizzazione, intervallo di colori per la mappa (in unità originali),
# parametri per i dati dimostrativi e spiegazione chimica.
GAS = {
    "NO₂ – biossido di azoto": {
        "collezione": "COPERNICUS/S5P/OFFL/L3_NO2",
        "banda": "tropospheric_NO2_column_number_density",
        "fattore": 1e6,
        "unita": "µmol/m²",
        "vis": (0, 0.0002),
        "demo": {"base": 60, "stagione": 0.45, "rumore": 0.12, "lockdown": 0.35, "trend": -0.02, "estate_max": False},
        "spiegazione": """
**Che cosa misura.** La quantità di NO₂ nella troposfera, cioè nei primi 10–15 km di atmosfera,
sommata lungo la verticale sopra ogni punto.

**Da dove viene.** Dalle combustioni ad alta temperatura: traffico, riscaldamento, industria,
centrali. Nella fiamma l'azoto e l'ossigeno dell'aria formano NO, che reagisce con l'ozono
e diventa NO₂ (NO + O₃ → NO₂ + O₂).

**Perché sale d'inverno.** Lo strato d'aria vicino al suolo è più basso e mescola meno,
si accendono i riscaldamenti, e con meno luce l'NO₂ si scinde più lentamente
(NO₂ + luce → NO + O). Vive poche ore, quindi la mappa mostra bene dove viene emesso.

**Perché conta.** È un precursore dell'ozono a livello del suolo e del particolato fine.
""",
    },
    "CH₄ – metano": {
        "collezione": "COPERNICUS/S5P/OFFL/L3_CH4",
        "banda": "CH4_column_volume_mixing_ratio_dry_air",
        "fattore": 1,
        "unita": "ppb",
        "vis": (1850, 1980),
        "demo": {"base": 1900, "stagione": 0.004, "rumore": 0.002, "lockdown": 0, "trend": 0.006, "estate_max": False, "additivo": True},
        "spiegazione": """
**Che cosa misura.** La frazione media di metano nella colonna d'aria secca, in parti per
miliardo (ppb).

**Da dove viene.** Allevamenti, risaie, discariche, perdite da estrazione e distribuzione di gas.

**Perché varia poco.** Il metano vive circa un decennio, quindi è ben mescolato nell'atmosfera:
le differenze tra un luogo e l'altro sono di pochi punti percentuali. La crescita negli anni
è il segnale più chiaro. Viene distrutto soprattutto dal radicale ossidrile (OH).

**Attenzione.** Con nuvole o neve il satellite non misura: i dati del metano hanno molti buchi.
""",
    },
    "O₃ – ozono (colonna totale)": {
        "collezione": "COPERNICUS/S5P/OFFL/L3_O3",
        "banda": "O3_column_number_density",
        "fattore": 1 / 4.4615e-4,
        "unita": "unità Dobson (DU)",
        "vis": (0.12, 0.16),
        "demo": {"base": 320, "stagione": 0.08, "rumore": 0.02, "lockdown": 0, "trend": 0, "estate_max": False, "picco_primavera": True},
        "spiegazione": """
**Che cosa misura.** Tutto l'ozono della colonna d'aria, espresso in unità Dobson.
Circa il 90% si trova nella stratosfera, lo strato che ci protegge dagli ultravioletti.

**Perché varia con le stagioni.** I movimenti dell'atmosfera trasportano ozono dalle regioni
tropicali, dove si forma, verso le medie latitudini: il massimo è in primavera.

**Attenzione.** Questa misura non è l'ozono che respiriamo. L'ozono al suolo è un inquinante
secondario, prodotto dalla luce solare a partire da ossidi di azoto e composti organici volatili.
""",
    },
    "SO₂ – anidride solforosa": {
        "collezione": "COPERNICUS/S5P/OFFL/L3_SO2",
        "banda": "SO2_column_number_density",
        "fattore": 1e6,
        "unita": "µmol/m²",
        "vis": (0, 0.0005),
        "demo": {"base": 40, "stagione": 0.2, "rumore": 0.6, "lockdown": 0.1, "trend": -0.03, "estate_max": False},
        "spiegazione": """
**Che cosa misura.** La quantità di SO₂ nella colonna d'aria.

**Da dove viene.** Dalla combustione di combustibili che contengono zolfo (carbone, olio
combustibile pesante, raffinerie, navi) e dai vulcani. In Italia il segnale più forte
è quello dell'Etna.

**Attenzione.** Lontano dai vulcani il segnale è debole e i dati sono molto rumorosi:
le medie mensili possono anche risultare negative. È un limite dello strumento, non
un errore del calcolo.
""",
    },
    "CO – monossido di carbonio": {
        "collezione": "COPERNICUS/S5P/OFFL/L3_CO",
        "banda": "CO_column_number_density",
        "fattore": 1e3,
        "unita": "mmol/m²",
        "vis": (0.02, 0.05),
        "demo": {"base": 32, "stagione": 0.12, "rumore": 0.05, "lockdown": 0.05, "trend": -0.01, "estate_max": False},
        "spiegazione": """
**Che cosa misura.** La quantità di CO nella colonna d'aria.

**Da dove viene.** Dalle combustioni incomplete: incendi, riscaldamento a legna, traffico.

**Perché si sposta.** Il CO vive uno o due mesi, quindi viene trasportato lontano dalle fonti.
Un grande incendio può alzare i valori su intere regioni.
""",
    },
    "HCHO – formaldeide": {
        "collezione": "COPERNICUS/S5P/OFFL/L3_HCHO",
        "banda": "tropospheric_HCHO_column_number_density",
        "fattore": 1e6,
        "unita": "µmol/m²",
        "vis": (0, 0.0003),
        "demo": {"base": 90, "stagione": 0.4, "rumore": 0.15, "lockdown": 0, "trend": 0, "estate_max": True},
        "spiegazione": """
**Che cosa misura.** La quantità di formaldeide nella troposfera.

**Da dove viene.** Quasi tutta si forma in atmosfera, dall'ossidazione dei composti organici
volatili. In estate la fonte principale è l'isoprene emesso dalla vegetazione con il caldo.

**Perché sale d'estate.** Più caldo e più luce significano più isoprene e più ossidazione.
Anche gli incendi ne producono molta.
""",
    },
}

SCALA_M = 1113.2  # risoluzione dei dati L3 Sentinel-5P in Earth Engine (metri)


def segreto(chiave: str, predefinito=None):
    """Legge un valore da .streamlit/secrets.toml senza errori se il file non esiste."""
    try:
        return st.secrets[chiave] if chiave in st.secrets else predefinito
    except Exception:  # noqa: BLE001
        return predefinito


# ---------------------------------------------------------------------------
# Dati dimostrativi (non reali)
# ---------------------------------------------------------------------------

def serie_demo(nome_gas: str, citta: str, anno_inizio: int, anno_fine: int) -> pd.DataFrame:
    """Genera una serie mensile plausibile ma inventata, sempre uguale per la stessa scelta."""
    p = GAS[nome_gas]["demo"]
    seme = zlib.crc32(f"{nome_gas}-{citta}".encode())
    rng = np.random.default_rng(seme)
    peso_citta = 0.6 + (seme % 100) / 100  # ogni città ha un livello diverso
    if p.get("additivo"):
        peso_citta = 1 + ((seme % 40) - 20) / 2000

    righe = []
    for anno in range(anno_inizio, anno_fine + 1):
        for mese in range(1, 13):
            if p.get("estate_max"):
                fase = math.cos((mese - 7) / 12 * 2 * math.pi)
            elif p.get("picco_primavera"):
                fase = math.cos((mese - 4) / 12 * 2 * math.pi)
            else:
                fase = math.cos((mese - 1) / 12 * 2 * math.pi)
            valore = p["base"] * peso_citta
            valore *= 1 + p["stagione"] * fase
            valore *= 1 + p["trend"] * (anno - 2019)
            if anno == 2020 and mese in (3, 4):
                valore *= 1 - p["lockdown"]
            valore *= 1 + p["rumore"] * rng.normal()
            righe.append({"mese": pd.Timestamp(anno, mese, 1), "valore": valore, "citta": citta})
    return pd.DataFrame(righe)


# ---------------------------------------------------------------------------
# Dati reali da Google Earth Engine
# ---------------------------------------------------------------------------

def inizializza_earth_engine(progetto: str) -> str | None:
    """Collega l'app a Earth Engine. Restituisce un messaggio d'errore o None se va tutto bene."""
    try:
        import ee
    except ImportError:
        return "Manca la libreria earthengine-api: installala con  pip install earthengine-api"

    try:
        account = segreto("gee_service_account")
        if account:
            # Pubblicazione online: chiave di un account di servizio salvata nei secrets
            info = dict(account)
            credenziali = ee.ServiceAccountCredentials(info["client_email"], key_data=json.dumps(info))
            ee.Initialize(credenziali, project=progetto or info.get("project_id"))
        else:
            # Uso sul proprio computer: prima eseguire una volta  earthengine authenticate
            ee.Initialize(project=progetto)
        return None
    except Exception as errore:  # noqa: BLE001
        return f"Collegamento a Earth Engine non riuscito: {errore}"


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def serie_gee(nome_gas: str, citta: str, raggio_km: int, anno_inizio: int, anno_fine: int, progetto: str) -> pd.DataFrame:
    """Media mensile del gas in un cerchio intorno alla città, calcolata sui server di Earth Engine."""
    import ee

    g = GAS[nome_gas]
    lat, lon = CITTA[citta]
    area = ee.Geometry.Point([lon, lat]).buffer(raggio_km * 1000)
    dati = (
        ee.ImageCollection(g["collezione"])
        .select(g["banda"])
        .filterDate(f"{anno_inizio}-01-01", f"{anno_fine + 1}-01-01")
    )
    inizio = ee.Date.fromYMD(anno_inizio, 1, 1)
    numero_mesi = (anno_fine - anno_inizio + 1) * 12

    def media_del_mese(i):
        d = inizio.advance(i, "month")
        immagine = dati.filterDate(d, d.advance(1, "month")).mean()
        valore = immagine.reduceRegion(
            reducer=ee.Reducer.mean(), geometry=area, scale=SCALA_M, maxPixels=1e9
        ).get(g["banda"], -9999)
        return ee.Feature(None, {"mese": d.format("YYYY-MM-01"), "valore": valore})

    risultato = ee.FeatureCollection(ee.List.sequence(0, numero_mesi - 1).map(media_del_mese)).getInfo()
    righe = []
    for f in risultato["features"]:
        v = f["properties"].get("valore")
        if v is None or v == -9999:
            continue
        righe.append({"mese": pd.Timestamp(f["properties"]["mese"]), "valore": v * g["fattore"], "citta": citta})
    return pd.DataFrame(righe, columns=["mese", "valore", "citta"])


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def url_mappa_gee(nome_gas: str, anno_inizio: int, anno_fine: int, progetto: str) -> str:
    """Indirizzo delle 'mattonelle' della mappa media del periodo, da sovrapporre alla cartina."""
    import ee

    g = GAS[nome_gas]
    immagine = (
        ee.ImageCollection(g["collezione"])
        .select(g["banda"])
        .filterDate(f"{anno_inizio}-01-01", f"{anno_fine + 1}-01-01")
        .mean()
    )
    vmin, vmax = g["vis"]
    palette = ["000004", "2c105c", "711f81", "b63679", "ee605e", "fdae78", "fcfdbf"]
    mappa = immagine.getMapId({"min": vmin, "max": vmax, "palette": palette})
    return mappa["tile_fetcher"].url_format


# ---------------------------------------------------------------------------
# Mappa a livelli di colore per regioni e province
# ---------------------------------------------------------------------------

CARTELLA = Path(__file__).parent / "confini"
FILE_CONFINI = {"Regioni": CARTELLA / "regioni.geojson", "Province": CARTELLA / "province.geojson"}

# Scala di colori per gas (nomi delle scale di ColorBrewer usate da folium)
PALETTE = {"NO₂": "YlOrRd", "CH₄": "OrRd", "O₃": "PuBu", "SO₂": "YlOrBr", "CO": "RdPu", "HCHO": "YlGn"}

STAGIONI = {
    "Tutto l'anno": None,
    "Inverno (dic–feb)": (12, 2),
    "Primavera (mar–mag)": (3, 5),
    "Estate (giu–ago)": (6, 8),
    "Autunno (set–nov)": (9, 11),
}


@st.cache_data(show_spinner=False)
def carica_confini(livello: str) -> dict:
    """Confini ISTAT semplificati (fonte: openpolis/geojson-italy)."""
    with open(FILE_CONFINI[livello], encoding="utf-8") as f:
        return json.load(f)


def intervallo_date(anno: int, stagione: str) -> tuple[str, str]:
    """Date di inizio (inclusa) e fine (esclusa) del periodo scelto."""
    mesi = STAGIONI[stagione]
    if mesi is None:
        return f"{anno}-01-01", f"{anno + 1}-01-01"
    m0, m1 = mesi
    if m0 == 12:  # l'inverno 2023 va da dicembre 2022 a febbraio 2023
        return f"{anno - 1}-12-01", f"{anno}-03-01"
    return f"{anno}-{m0:02d}-01", f"{anno}-{m1 + 1:02d}-01"


def centro(geometria: dict) -> tuple[float, float]:
    """Centro approssimato di un poligono: media dei vertici (basta per i dati dimostrativi)."""
    punti = []

    def raccogli(c):
        if isinstance(c[0], (int, float)):
            punti.append(c)
        else:
            for x in c:
                raccogli(x)

    raccogli(geometria["coordinates"])
    return (sum(p[1] for p in punti) / len(punti), sum(p[0] for p in punti) / len(punti))


def _demo_aree(nome_gas: str, livello: str, anno: int, mese: int, chiave: str) -> pd.DataFrame:
    """Valori inventati ma con una geografia plausibile, per un mese 'tipo' di un anno."""
    p = GAS[nome_gas]["demo"]
    sigla = nome_gas.split()[0]
    righe = []
    for f in carica_confini(livello)["features"]:
        nome = f["properties"]["nome"]
        lat, lon = centro(f["geometry"])
        rng = np.random.default_rng(zlib.crc32(f"{sigla}-{nome}-{chiave}".encode()))
        padana = math.exp(-((lat - 45.2) ** 2) / 0.8 - ((lon - 10.2) ** 2) / 8)  # Pianura Padana
        if sigla == "NO₂":
            fattore = 0.5 + 1.6 * padana
        elif sigla == "SO₂":
            fattore = 0.6 + 4 * math.exp(-((lat - 37.75) ** 2 + (lon - 15.0) ** 2) / 0.3)  # Etna
        elif sigla == "HCHO":
            fattore = 0.8 + 0.06 * (46 - lat)
        elif sigla == "O₃":
            fattore = 0.94 + 0.012 * (lat - 36)
        elif sigla == "CH₄":
            fattore = 1 + 0.008 * padana
        else:
            fattore = 0.85 + 0.4 * padana
        if p.get("estate_max"):
            fase = math.cos((mese - 7) / 12 * 2 * math.pi)
        elif p.get("picco_primavera"):
            fase = math.cos((mese - 4) / 12 * 2 * math.pi)
        else:
            fase = math.cos((mese - 1) / 12 * 2 * math.pi)
        rumore = p["rumore"] / 3 if not p.get("additivo") else p["rumore"] / 6
        valore = p["base"] * fattore * (1 + p["stagione"] * fase) * (1 + rumore * rng.normal())
        valore *= 1 + p["trend"] * (anno - 2019)
        if anno == 2020 and mese in (3, 4):
            valore *= 1 - p["lockdown"]
        righe.append({"nome": nome, "valore": valore})
    return pd.DataFrame(righe)


def valori_demo(nome_gas: str, livello: str, anno: int, stagione: str) -> pd.DataFrame:
    """Valori inventati per la mappa di un anno o di una stagione."""
    mesi = STAGIONI[stagione]
    mese_medio = 7 if mesi is None else (1 if mesi[0] == 12 else (mesi[0] + mesi[1]) // 2)
    return _demo_aree(nome_gas, livello, anno, mese_medio, str(anno))


def mensili_demo(nome_gas: str, livello: str, anno: int) -> pd.DataFrame:
    """Valori inventati mese per mese, per l'animazione."""
    tabelle = []
    for mese in range(1, 13):
        t = _demo_aree(nome_gas, livello, anno, mese, f"{anno}-{mese}")
        t["mese"] = pd.Timestamp(anno, mese, 1)
        tabelle.append(t)
    return pd.concat(tabelle, ignore_index=True)


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def valori_gee(nome_gas: str, livello: str, anno: int, stagione: str, progetto: str) -> pd.DataFrame:
    """Media del gas in ogni regione o provincia, calcolata sui server di Earth Engine."""
    import ee

    g = GAS[nome_gas]
    inizio, fine = intervallo_date(anno, stagione)
    immagine = ee.ImageCollection(g["collezione"]).select(g["banda"]).filterDate(inizio, fine).mean()
    aree = ee.FeatureCollection([
        ee.Feature(ee.Geometry(f["geometry"]), {"nome": f["properties"]["nome"]})
        for f in carica_confini(livello)["features"]
    ])
    medie = immagine.reduceRegions(collection=aree, reducer=ee.Reducer.mean(), scale=SCALA_M)
    solo_valori = medie.map(lambda f: ee.Feature(None, {"nome": f.get("nome"), "valore": f.get("mean")}))
    righe = []
    for f in solo_valori.getInfo()["features"]:
        v = f["properties"].get("valore")
        if v is not None:
            righe.append({"nome": f["properties"]["nome"], "valore": v * g["fattore"]})
    return pd.DataFrame(righe, columns=["nome", "valore"])


def soglie_colori(valori: pd.Series, metodo: str, classi: int) -> list[float]:
    """Limiti delle classi di colore."""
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


def mappa_livelli(confini: dict, valori: pd.DataFrame, nome_gas: str, limiti: list[float]) -> folium.Map:
    gas = GAS[nome_gas]
    tabella = valori.set_index("nome")["valore"]
    geo = json.loads(json.dumps(confini))  # copia, per aggiungere i valori ai tooltip
    for f in geo["features"]:
        v = tabella.get(f["properties"]["nome"])
        f["properties"]["valore_testo"] = "nessun dato" if v is None or pd.isna(v) else f"{v:,.1f} {gas['unita']}"

    cartina = folium.Map(location=[41.9, 12.5], zoom_start=6, tiles="CartoDB positron")
    strato = folium.Choropleth(
        geo_data=geo,
        data=valori,
        columns=["nome", "valore"],
        key_on="feature.properties.nome",
        bins=limiti,
        fill_color=PALETTE.get(nome_gas.split()[0], "YlOrRd"),
        fill_opacity=0.8,
        line_opacity=0.4,
        line_weight=0.6,
        nan_fill_color="#dddddd",
        legend_name=f"{nome_gas} ({gas['unita']})",
        highlight=True,
    ).add_to(cartina)
    strato.geojson.add_child(
        folium.features.GeoJsonTooltip(fields=["nome", "valore_testo"], aliases=["", ""], labels=False)
    )
    return cartina


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def mensili_gee(nome_gas: str, livello: str, anno: int, progetto: str) -> pd.DataFrame:
    """Media di ogni mese dell'anno per ogni area, calcolata sui server di Earth Engine.
    Un anno alla volta, per restare sotto il limite di 5.000 risultati per richiesta."""
    import ee

    g = GAS[nome_gas]
    dati = ee.ImageCollection(g["collezione"]).select(g["banda"])
    aree = ee.FeatureCollection([
        ee.Feature(ee.Geometry(f["geometry"]), {"nome": f["properties"]["nome"]})
        for f in carica_confini(livello)["features"]
    ])

    def del_mese(m):
        inizio = ee.Date.fromYMD(anno, m, 1)
        immagine = dati.filterDate(inizio, inizio.advance(1, "month")).mean()
        medie = immagine.reduceRegions(collection=aree, reducer=ee.Reducer.mean(), scale=SCALA_M)
        return medie.map(lambda f: ee.Feature(None, {
            "nome": f.get("nome"), "mese": inizio.format("YYYY-MM-01"), "valore": f.get("mean"),
        }))

    tutte = ee.FeatureCollection(ee.List.sequence(1, 12).map(del_mese)).flatten()
    righe = []
    for f in tutte.getInfo()["features"]:
        pr = f["properties"]
        if pr.get("valore") is not None:
            righe.append({"nome": pr["nome"], "mese": pd.Timestamp(pr["mese"]), "valore": pr["valore"] * g["fattore"]})
    return pd.DataFrame(righe, columns=["nome", "mese", "valore"])


NOMI_MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]


def raggruppa_tempo(mensili: pd.DataFrame, passo: str) -> pd.DataFrame:
    """Prepara i fotogrammi: un'etichetta e un ordine per ogni mese o stagione."""
    d = mensili.copy()
    if passo == "Mese per mese":
        d["etichetta"] = d["mese"].apply(lambda t: f"{NOMI_MESI[t.month - 1]} {t.year}")
        d["ordine"] = d["mese"]
        return d[["nome", "etichetta", "ordine", "valore"]]
    # Stagioni: dicembre conta nell'inverno dell'anno successivo
    nomi = {12: "inverno", 1: "inverno", 2: "inverno", 3: "primavera", 4: "primavera", 5: "primavera",
            6: "estate", 7: "estate", 8: "estate", 9: "autunno", 10: "autunno", 11: "autunno"}
    numero = {"inverno": 0, "primavera": 1, "estate": 2, "autunno": 3}
    d["anno_st"] = d["mese"].dt.year + (d["mese"].dt.month == 12).astype(int)
    d["stagione"] = d["mese"].dt.month.map(nomi)
    d = d[d["anno_st"] <= mensili["mese"].dt.year.max()]  # l'ultimo dicembre resta fuori
    g = d.groupby(["nome", "anno_st", "stagione"], as_index=False)["valore"].mean()
    g["etichetta"] = g["stagione"] + " " + g["anno_st"].astype(str)
    g["ordine"] = g["anno_st"] * 10 + g["stagione"].map(numero)
    return g[["nome", "etichetta", "ordine", "valore"]]


def scala_a_livelli(nome_palette: str, classi: int) -> list:
    """Scala di colori 'a gradini' per plotly: un colore pieno per ogni classe, tutte della stessa altezza."""
    base = getattr(px.colors.sequential, nome_palette, px.colors.sequential.YlOrRd)
    colori = px.colors.sample_colorscale(base, [i / max(classi - 1, 1) for i in range(classi)])
    scala = []
    for i, colore in enumerate(colori):
        scala += [[i / classi, colore], [(i + 1) / classi, colore]]
    return scala


def figura_animata(confini: dict, fotogrammi: pd.DataFrame, nome_gas: str, limiti: list[float]) -> go.Figure:
    """Mappa con cursore temporale e pulsante di riproduzione. La scala dei colori è la stessa
    per tutti i fotogrammi, così un cambio di colore è un cambio reale di concentrazione."""
    gas = GAS[nome_gas]
    nomi = [f["properties"]["nome"] for f in confini["features"]]
    ordine = fotogrammi.drop_duplicates("etichetta").sort_values("ordine")["etichetta"].tolist()
    tabella = fotogrammi.pivot_table(index="nome", columns="etichetta", values="valore").reindex(nomi)
    classi = len(limiti) - 1
    scala = scala_a_livelli(PALETTE.get(nome_gas.split()[0], "YlOrRd"), classi)

    def strato(etichetta):
        valori = tabella[etichetta]
        # il colore dipende dalla classe (0, 1, 2…), il valore vero resta nel tooltip
        livelli = np.clip(np.digitize(valori, limiti[1:-1]), 0, classi - 1).astype(float)
        livelli[valori.isna().to_numpy()] = np.nan
        return go.Choroplethmap(
            geojson=confini, locations=nomi, featureidkey="properties.nome",
            z=livelli, zmin=-0.5, zmax=classi - 0.5, colorscale=scala, customdata=valori.to_numpy(),
            marker_line_width=0.5, marker_line_color="white", marker_opacity=0.9,
            colorbar=dict(title=gas["unita"], tickvals=[i - 0.5 for i in range(classi + 1)],
                          ticktext=[f"{x:,.1f}" for x in limiti], len=0.8),
            hovertemplate="<b>%{location}</b><br>%{customdata:,.1f} " + gas["unita"] + "<extra></extra>",
        )

    figura = go.Figure(data=[strato(ordine[0])], frames=[go.Frame(data=[strato(e)], name=e) for e in ordine])
    figura.update_layout(
        # sfondo neutro: non serve scaricare cartine, i colori delle aree sono il contenuto
        map=dict(style="white-bg", center=dict(lat=41.9, lon=12.5), zoom=4.7),
        height=680, margin=dict(l=0, r=0, t=10, b=0),
        updatemenus=[dict(
            type="buttons", direction="left", x=0.02, y=0.02, xanchor="left", yanchor="bottom", showactive=False,
            buttons=[
                dict(label="▶ Avvia", method="animate",
                     args=[None, {"frame": {"duration": 700, "redraw": True}, "fromcurrent": True,
                                  "transition": {"duration": 0}}]),
                dict(label="⏸ Pausa", method="animate",
                     args=[[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]),
            ],
        )],
        sliders=[dict(
            active=0, x=0.2, len=0.78, y=0.02, yanchor="bottom", pad=dict(t=0, b=0),
            currentvalue=dict(prefix="Periodo: ", font=dict(size=15)),
            steps=[dict(label=e, method="animate",
                        args=[[e], {"frame": {"duration": 0, "redraw": True}, "mode": "immediate"}])
                   for e in ordine],
        )],
    )
    return figura


# ---------------------------------------------------------------------------
# Interfaccia
# ---------------------------------------------------------------------------

st.title("🛰️ SPECTRA")
st.caption(
    "**S**atellite **P**latform for **E**nvironmental **C**hemistry, **T**racking and **R**egional **A**nalysis"
    " · un progetto Officina Scientifica"
)
st.markdown("La chimica dell'aria sopra l'Italia, misurata dal satellite Copernicus Sentinel-5P.")

with st.sidebar:
    st.markdown("### 🛰️ SPECTRA")
    st.header("Impostazioni")
    modalita = st.radio(
        "Fonte dei dati",
        ["Dimostrativa (dati di esempio)", "Earth Engine (dati reali)"],
        help="La modalità dimostrativa serve a provare l'interfaccia: i numeri sono inventati.",
    )
    progetto = ""
    if modalita.startswith("Earth"):
        progetto = st.text_input(
            "Progetto Google Cloud",
            value=segreto("gee_project", ""),
            help="Il nome del progetto registrato su Earth Engine.",
        )
    nome_gas = st.selectbox("Gas", list(GAS.keys()))

gas = GAS[nome_gas]
reale = modalita.startswith("Earth")

if reale:
    if not progetto:
        st.warning("Inserisci il nome del tuo progetto Google Cloud nella barra a sinistra.")
        st.stop()
    errore = inizializza_earth_engine(progetto)
    if errore:
        st.error(errore)
        st.stop()
else:
    st.warning("Modalità dimostrativa: i valori sono **inventati** e servono solo a provare l'interfaccia.")

scheda_mappa, scheda_tempo = st.tabs(["🗺️ Mappa dell'Italia", "📈 Andamento nel tempo"])

# ===========================================================================
# Scheda 1: mappa a livelli di colore
# ===========================================================================
with scheda_mappa:
    c1, c2, c3, c4 = st.columns(4)
    livello = c1.radio("Suddivisione", ["Regioni", "Province"], horizontal=True)
    anno_mappa = c2.selectbox("Anno", list(range(2025, 2018, -1)))
    stagione = c3.selectbox("Periodo dell'anno", list(STAGIONI.keys()))
    metodo = c4.radio(
        "Classi di colore", ["Quantili", "Intervalli uguali"], horizontal=True,
        help="Quantili: ogni colore ha lo stesso numero di aree, utile per confrontare. "
             "Intervalli uguali: ogni colore copre lo stesso intervallo di valori, utile per vedere i salti.",
    )
    classi = st.slider("Numero di livelli di colore", 3, 9, 6)

    if reale:
        with st.spinner("Calcolo delle medie per area sui server di Earth Engine…"):
            try:
                valori = valori_gee(nome_gas, livello, anno_mappa, stagione, progetto)
            except Exception as e:  # noqa: BLE001
                st.error(f"Errore nel calcolo: {e}")
                valori = pd.DataFrame(columns=["nome", "valore"])
    else:
        valori = valori_demo(nome_gas, livello, anno_mappa, stagione)

    if valori.empty:
        st.error("Nessun dato per questa scelta: prova un altro periodo o un altro gas.")
    else:
        limiti = soglie_colori(valori["valore"], metodo, classi)
        col_mappa, col_classifica = st.columns([3, 1])
        with col_mappa:
            st_folium(
                mappa_livelli(carica_confini(livello), valori, nome_gas, limiti),
                height=620, use_container_width=True, returned_objects=[],
            )
            inizio, fine = intervallo_date(anno_mappa, stagione)
            st.caption(
                f"Media di {nome_gas} dal {inizio} al {pd.Timestamp(fine) - pd.Timedelta(days=1):%Y-%m-%d}. "
                "Passa il mouse su un'area per leggere il valore. Grigio = nessun dato."
            )
        with col_classifica:
            ordinati = valori.sort_values("valore", ascending=False)
            st.markdown(f"**Valori più alti** ({gas['unita']})")
            st.dataframe(ordinati.head(5).set_index("nome").round(1), width="stretch")
            st.markdown("**Valori più bassi**")
            st.dataframe(ordinati.tail(5).iloc[::-1].set_index("nome").round(1), width="stretch")
            st.download_button(
                "Scarica CSV", ordinati.round(3).to_csv(index=False).encode("utf-8"),
                file_name=f"mappa_{nome_gas.split()[0]}_{livello.lower()}_{anno_mappa}.csv", mime="text/csv",
            )

    st.markdown("### Evoluzione nel tempo")
    st.caption(
        "Premi ▶ Avvia o trascina il cursore sotto la mappa: i colori cambiano con la concentrazione. "
        "La scala dei colori è la stessa per tutto il periodo, quindi i colori sono confrontabili tra loro."
    )
    a1, a2 = st.columns([2, 1])
    anni_anim = a1.slider("Anni da animare", 2019, 2025, (2024, 2025), key="anni_anim")
    passo = a2.radio("Passo", ["Mese per mese", "Stagione per stagione"], horizontal=True)

    tabelle_anim = []
    if reale:
        with st.spinner("Calcolo delle medie mensili per area su Earth Engine (circa un minuto per anno)…"):
            for anno in range(anni_anim[0], anni_anim[1] + 1):
                try:
                    tabelle_anim.append(mensili_gee(nome_gas, livello, anno, progetto))
                except Exception as e:  # noqa: BLE001
                    st.error(f"{anno}: errore nel calcolo ({e})")
    else:
        tabelle_anim = [mensili_demo(nome_gas, livello, anno) for anno in range(anni_anim[0], anni_anim[1] + 1)]
    mensili = pd.concat(tabelle_anim, ignore_index=True) if tabelle_anim else pd.DataFrame()

    if mensili.empty:
        st.error("Nessun dato per l'animazione in questo periodo.")
    else:
        fotogrammi = raggruppa_tempo(mensili, passo)
        limiti_anim = soglie_colori(fotogrammi["valore"], metodo, classi)
        st.plotly_chart(figura_animata(carica_confini(livello), fotogrammi, nome_gas, limiti_anim), width="stretch")

        media = (fotogrammi.groupby(["ordine", "etichetta"], as_index=False)["valore"].mean()
                 .sort_values("ordine"))
        andamento = px.line(media, x="etichetta", y="valore", markers=True,
                            labels={"etichetta": "", "valore": gas["unita"]})
        andamento.update_layout(height=260, margin=dict(l=10, r=10, t=36, b=10),
                                title=dict(text=f"Media delle {livello.lower()} nel periodo", font=dict(size=14)))
        andamento.update_xaxes(type="category")
        st.plotly_chart(andamento, width="stretch")

    with st.expander("Cosa stai guardando", expanded=True):
        st.markdown(gas["spiegazione"])

# ===========================================================================
# Scheda 2: andamento nel tempo per città
# ===========================================================================
with scheda_tempo:
    c1, c2, c3 = st.columns([2, 1, 1])
    citta_scelte = c1.multiselect("Città o aree da confrontare", list(CITTA.keys()), default=["Milano", "Roma"])
    raggio = c2.slider("Raggio intorno alla città (km)", 10, 50, 20, step=5)
    anno_inizio, anno_fine = c3.slider("Periodo", 2019, 2025, (2019, 2025))

    if not citta_scelte:
        st.info("Scegli almeno una città.")
    else:
        if reale:
            tabelle = []
            with st.spinner("Calcolo delle medie mensili sui server di Earth Engine…"):
                for c in citta_scelte:
                    try:
                        tabelle.append(serie_gee(nome_gas, c, raggio, anno_inizio, anno_fine, progetto))
                    except Exception as e:  # noqa: BLE001
                        st.error(f"{c}: errore nel calcolo ({e})")
            dati = pd.concat(tabelle) if tabelle else pd.DataFrame(columns=["mese", "valore", "citta"])
        else:
            dati = pd.concat([serie_demo(nome_gas, c, anno_inizio, anno_fine) for c in citta_scelte])

        if dati.empty:
            st.error("Nessun dato disponibile per questa scelta.")
        else:
            principale = citta_scelte[0]
            d0 = dati[dati["citta"] == principale].copy()
            d0["mese_n"] = d0["mese"].dt.month
            inverno = d0[d0["mese_n"].isin([12, 1, 2])]["valore"].mean()
            estate = d0[d0["mese_n"].isin([6, 7, 8])]["valore"].mean()

            st.subheader(f"{nome_gas} · {principale}")
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Media del periodo", f"{d0['valore'].mean():,.1f} {gas['unita']}")
            k2.metric("Media invernale (dic–feb)", f"{inverno:,.1f}")
            k3.metric("Media estiva (giu–ago)", f"{estate:,.1f}")
            if not d0.empty:
                picco = d0.loc[d0["valore"].idxmax()]
                MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
                k4.metric("Mese più alto", f"{MESI[picco['mese'].month - 1]} {picco['mese'].year}")

            grafico = px.line(
                dati, x="mese", y="valore", color="citta", markers=True,
                labels={"mese": "", "valore": gas["unita"], "citta": "Area"},
            )
            grafico.update_layout(height=420, legend=dict(orientation="h", y=1.08), margin=dict(l=10, r=10, t=30, b=10))
            if anno_inizio <= 2020 <= anno_fine:
                grafico.add_vrect(x0="2020-03-01", x1="2020-05-01", fillcolor="grey", opacity=0.15, line_width=0,
                                  annotation_text="lockdown", annotation_position="top left")
            st.plotly_chart(grafico, width="stretch")

            with st.expander("Tabella dei dati"):
                tabella = dati.pivot_table(index="mese", columns="citta", values="valore").round(2)
                tabella.index = tabella.index.strftime("%Y-%m")
                st.dataframe(tabella, width="stretch")
                st.download_button(
                    "Scarica CSV", tabella.to_csv().encode("utf-8"),
                    file_name=f"andamento_{nome_gas.split()[0]}_{anno_inizio}-{anno_fine}.csv", mime="text/csv",
                )

st.divider()
st.caption(
    "Dati: Copernicus Sentinel-5P (ESA/Commissione europea), prodotti L3 OFFL elaborati da Google Earth Engine. "
    "Confini amministrativi: ISTAT, tramite openpolis/geojson-italy (licenza CC BY). "
    "Risoluzione di qualche chilometro: le mappe mostrano città e regioni, non singoli impianti."
)
