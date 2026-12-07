"""
I moduli di SPECTRA e i loro indicatori.

Ogni indicatore dice:
- anni disponibili: (primo anno, None) significa "fino all'ultimo mese pubblicato"
- ritardo: quanti mesi passano, circa, prima che i dati di un mese siano pubblicati
- quale dato satellitare usare su Google Earth Engine e come trasformarlo ("immagine")
- unità di misura, colori, anni disponibili, passi temporali possibili
- se i valori di un periodo si fanno in media o si sommano (es. le piogge di un anno si sommano)
- come generare dati dimostrativi plausibili ("demo")
- la spiegazione scientifica mostrata nell'app (riscrivila con la tua voce!)

⚠️ Gli identificativi dei dataset Earth Engine vanno verificati la prima volta che si usano i dati reali:
   ogni tanto Google pubblica nuove versioni (soprattutto Global Forest Change).
"""

from __future__ import annotations

import math

import pandas as pd

# ---------------------------------------------------------------------------
# Funzioni di supporto per Earth Engine
# ---------------------------------------------------------------------------


def media_collezione(ee, collezione_id, banda, inizio, fine, fattore=1.0, scarto=0.0, trasforma=None):
    """Media del periodo di una collezione di immagini, convertita nell'unità di misura voluta.
    Se nel periodo non c'è nessuna immagine restituisce un'immagine vuota invece di dare errore."""
    col = ee.ImageCollection(collezione_id).filterDate(inizio, fine).select(banda)
    if trasforma is not None:
        col = col.map(lambda i: trasforma(i).rename(banda).copyProperties(i, ["system:time_start"]))
    vuota = ee.Image.constant(0).updateMask(ee.Image.constant(0)).rename(banda)
    immagine = ee.Image(ee.Algorithms.If(col.size().gt(0), col.mean(), vuota))
    return immagine.multiply(fattore).add(scarto).rename("valore")


S5P = "COPERNICUS/S5P/OFFL/L3_{}"
ERA5_MESE = "ECMWF/ERA5_LAND/MONTHLY_AGGR"
HANSEN = "UMD/hansen/global_forest_change_2024_v1_12"  # ⚠️ verificare l'ultima versione nel catalogo

# ---------------------------------------------------------------------------
# Geografia dei dati dimostrativi (solo per inventare valori plausibili)
# ---------------------------------------------------------------------------


def _gauss(lat, lon, la0, lo0, s_lat, s_lon):
    return math.exp(-((lat - la0) ** 2) / s_lat - ((lon - lo0) ** 2) / s_lon)


def padana(lat, lon):
    return _gauss(lat, lon, 45.2, 10.2, 0.8, 8)


def alpi(lat, lon):
    return 1 / (1 + math.exp(-(lat - 45.9) * 6))


def appennino(lat, lon):
    asse_lon = 9.5 + (44.4 - lat) * 0.85  # l'Appennino corre da nord-ovest a sud-est
    return math.exp(-((lon - asse_lon) ** 2) / 0.35) if 38 < lat < 44.6 else 0.0


def sud(lat, lon):
    return max(0.0, (45.5 - lat) / 8)


GRANDI_CITTA = [(45.46, 9.19, 1.0), (41.90, 12.50, 0.9), (40.85, 14.27, 0.8), (45.07, 7.69, 0.6),
                (44.49, 11.34, 0.45), (43.77, 11.26, 0.4), (38.12, 13.36, 0.45), (41.12, 16.87, 0.35),
                (44.41, 8.95, 0.35), (37.50, 15.09, 0.35), (45.44, 12.32, 0.3)]


def citta(lat, lon, ampiezza=0.04):
    return sum(p * math.exp(-((lat - la) ** 2 + (lon - lo) ** 2) / ampiezza) for la, lo, p in GRANDI_CITTA)


def isole_e_sud_fuoco(lat, lon):
    return (_gauss(lat, lon, 40.1, 9.0, 0.8, 0.4) + _gauss(lat, lon, 37.8, 14.0, 0.5, 1.5)
            + _gauss(lat, lon, 38.8, 16.3, 0.4, 0.3) + 0.4 * _gauss(lat, lon, 41.8, 15.8, 0.2, 0.3))


def tra(data, inizio, fine):
    return pd.Timestamp(inizio) <= data <= pd.Timestamp(fine)


# ---------------------------------------------------------------------------
# Luoghi per i grafici nel tempo: nome -> (lat, lon, raggio in km)
# ---------------------------------------------------------------------------

CITTA = {
    "Milano": (45.4642, 9.1900, 20), "Torino": (45.0703, 7.6869, 20), "Venezia – Porto Marghera": (45.4790, 12.2400, 20),
    "Bologna": (44.4949, 11.3426, 20), "Genova": (44.4056, 8.9463, 15), "Firenze": (43.7696, 11.2558, 20),
    "Roma": (41.9028, 12.4964, 25), "Napoli": (40.8518, 14.2681, 20), "Bari": (41.1171, 16.8719, 20),
    "Taranto": (40.4644, 17.2470, 15), "Palermo": (38.1157, 13.3615, 20), "Catania": (37.5079, 15.0830, 20),
}
LAGHI = {
    "Lago di Garda": (45.62, 10.66, 18), "Lago Maggiore": (45.95, 8.64, 15), "Lago di Como": (46.00, 9.26, 12),
    "Lago Trasimeno": (43.13, 12.10, 9), "Lago di Bracciano": (42.12, 12.23, 6), "Lago di Bolsena": (42.60, 11.94, 8),
    "Delta del Po": (44.95, 12.42, 15), "Po a Pontelagoscuro": (44.89, 11.61, 6), "Laguna di Venezia": (45.40, 12.30, 12),
}
FORESTE = {
    "Altopiano di Asiago (tempesta Vaia)": (45.88, 11.52, 15), "Cadore e Agordino": (46.40, 12.10, 15),
    "Foreste Casentinesi": (43.85, 11.78, 12), "Foresta Umbra (Gargano)": (41.82, 15.98, 10),
    "Sila": (39.30, 16.50, 15), "Aspromonte": (38.15, 15.90, 12), "Montiferru (Sardegna)": (40.15, 8.60, 10),
    "Gallura": (40.95, 9.30, 15), "Madonie": (37.87, 14.05, 12), "Vesuvio": (40.82, 14.43, 6),
}
MONTAGNE = {
    "Monte Bianco": (45.83, 6.86, 12), "Monte Rosa": (45.94, 7.87, 12), "Ortles-Cevedale": (46.48, 10.58, 12),
    "Adamello": (46.15, 10.50, 12), "Dolomiti": (46.45, 11.85, 15), "Alpi Carniche": (46.55, 12.95, 12),
    "Gran Sasso": (42.45, 13.56, 10), "Majella": (42.08, 14.10, 8), "Sila": (39.30, 16.50, 12), "Etna": (37.75, 14.99, 10),
}

MARI = {
    "Golfo di Genova": (44.20, 9.00, 25), "Arcipelago Toscano": (42.75, 10.40, 25), "Golfo di Napoli": (40.65, 14.15, 20),
    "Stretto di Messina": (38.20, 15.55, 15), "Canale di Sicilia": (36.90, 12.50, 40), "Golfo di Taranto": (39.90, 17.20, 30),
    "Alto Adriatico (Venezia–Trieste)": (45.30, 13.00, 30), "Medio Adriatico (Ancona)": (43.80, 13.90, 30),
    "Basso Adriatico (Bari)": (41.50, 17.20, 30), "Bocche di Bonifacio": (41.35, 9.30, 15),
}

# ---------------------------------------------------------------------------
# Indicatori
# ---------------------------------------------------------------------------

_ARIA_GAS = {
    # id: (nome, sigla del prodotto, banda, fattore, unità, palette, demo)
    "no2": ("NO₂ – biossido di azoto", "NO2", "tropospheric_NO2_column_number_density", 1e6, "µmol/m²", "YlOrRd",
            dict(base=35, ampiezza=0.45, picco=1, rumore=0.07, trend=-0.02, buchi=0.1,
                 geo=lambda la, lo: 0.5 + 1.6 * padana(la, lo) + 0.6 * citta(la, lo),
                 eventi=lambda la, lo, t: 0.65 if tra(t, "2020-03-09", "2020-05-03") else 1.0)),
    "ch4": ("CH₄ – metano", "CH4", "CH4_column_volume_mixing_ratio_dry_air", 1, "ppb", "OrRd",
            dict(base=1900, ampiezza=0.004, picco=10, rumore=0.0015, trend=0.006, buchi=0.4,
                 geo=lambda la, lo: 1 + 0.008 * padana(la, lo))),
    "o3": ("O₃ – ozono (colonna totale)", "O3", "O3_column_number_density", 1 / 4.4615e-4, "unità Dobson (DU)", "PuBu",
           dict(base=320, ampiezza=0.08, picco=4, rumore=0.01, buchi=0.05,
                geo=lambda la, lo: 0.94 + 0.012 * (la - 36))),
    "so2": ("SO₂ – anidride solforosa", "SO2", "SO2_column_number_density", 1e6, "µmol/m²", "YlOrBr",
            dict(base=40, ampiezza=0.2, picco=1, rumore=0.2, trend=-0.03, buchi=0.1,
                 geo=lambda la, lo: 0.6 + 4 * _gauss(la, lo, 37.75, 15.0, 0.3, 0.3))),
    "co": ("CO – monossido di carbonio", "CO", "CO_column_number_density", 1e3, "mmol/m²", "RdPu",
           dict(base=30, ampiezza=0.12, picco=2, rumore=0.03, trend=-0.01, buchi=0.1,
                geo=lambda la, lo: 0.85 + 0.4 * padana(la, lo),
                eventi=lambda la, lo, t: 1 + 0.3 * isole_e_sud_fuoco(la, lo) if tra(t, "2021-07-20", "2021-08-31") else 1.0)),
    "hcho": ("HCHO – formaldeide", "HCHO", "tropospheric_HCHO_column_number_density", 1e6, "µmol/m²", "YlGn",
             dict(base=90, ampiezza=0.4, picco=7, rumore=0.08, buchi=0.15,
                  geo=lambda la, lo: 0.8 + 0.06 * (46 - la))),
}

_SPIEGAZIONI_ARIA = {
    "no2": """
**Che cosa misura.** La quantità di NO₂ nella troposfera, cioè nei primi 10–15 km di atmosfera,
sommata lungo la verticale sopra ogni punto.

**Da dove viene.** Dalle combustioni ad alta temperatura: traffico, riscaldamento, industria,
centrali. Nella fiamma l'azoto e l'ossigeno dell'aria formano NO, che reagisce con l'ozono
e diventa NO₂ (NO + O₃ → NO₂ + O₂).

**Perché sale d'inverno.** Lo strato d'aria vicino al suolo è più basso e mescola meno,
si accendono i riscaldamenti, e con meno luce l'NO₂ si scinde più lentamente
(NO₂ + luce → NO + O). Vive poche ore, quindi la mappa mostra bene dove viene emesso.
""",
    "ch4": """
**Che cosa misura.** La frazione media di metano nella colonna d'aria secca, in parti per miliardo (ppb).

**Da dove viene.** Allevamenti, risaie, discariche, perdite da estrazione e distribuzione di gas.

**Perché varia poco.** Il metano vive circa un decennio, quindi è ben mescolato: le differenze tra
un luogo e l'altro sono piccole. La crescita negli anni è il segnale più chiaro.
Con nuvole o neve il satellite non misura: i dati del metano hanno molti buchi.
""",
    "o3": """
**Che cosa misura.** Tutto l'ozono della colonna d'aria, in unità Dobson. Circa il 90% si trova nella
stratosfera, lo strato che ci protegge dagli ultravioletti. Il massimo è in primavera, per il trasporto
di ozono dalle regioni tropicali.

**Attenzione.** Non è l'ozono che respiriamo: quello al suolo è un inquinante secondario, prodotto dalla
luce solare a partire da ossidi di azoto e composti organici volatili.
""",
    "so2": """
**Che cosa misura.** La quantità di SO₂ nella colonna d'aria.

**Da dove viene.** Dai combustibili che contengono zolfo (carbone, olio pesante, raffinerie, navi) e dai
vulcani: in Italia il segnale più forte è quello dell'Etna. Lontano dai vulcani i dati sono molto
rumorosi e le medie possono anche risultare negative: è un limite dello strumento.
""",
    "co": """
**Che cosa misura.** La quantità di CO nella colonna d'aria.

**Da dove viene.** Dalle combustioni incomplete: incendi, riscaldamento a legna, traffico.
Vive uno o due mesi, quindi viaggia lontano: un grande incendio alza i valori su intere regioni.
""",
    "hcho": """
**Che cosa misura.** La quantità di formaldeide nella troposfera.

**Da dove viene.** Quasi tutta si forma in atmosfera dall'ossidazione dei composti organici volatili.
In estate la fonte principale è l'isoprene emesso dalla vegetazione con il caldo, per questo sale d'estate.
Anche gli incendi ne producono molta.
""",
}


def _indicatore_aria(gid):
    nome, sigla, banda, fattore, unita, palette, demo = _ARIA_GAS[gid]
    vis = {"no2": (0, 150), "ch4": (1850, 1980), "o3": (280, 380), "so2": (0, 300), "co": (20, 50), "hcho": (0, 300)}[gid]
    return dict(
        nome=nome, ritardo=0, unita=unita, palette=palette, anni=(2019, None), base="month", modo="media",
        passi=["Giorno per giorno", "Settimana per settimana", "Mese per mese", "Stagione per stagione", "Anno per anno"],
        scala=1113.2, vis=vis, fonte="Copernicus Sentinel-5P (TROPOMI), prodotti L3 OFFL",
        immagine=lambda ee, i, f, s=sigla, b=banda, k=fattore: media_collezione(ee, S5P.format(s), b, i, f, k),
        demo=demo, spiegazione=_SPIEGAZIONI_ARIA[gid],
    )


INDICATORI: dict[str, dict] = {f"aria_{g}": _indicatore_aria(g) for g in _ARIA_GAS}

PASSI_MENSILI = ["Mese per mese", "Stagione per stagione", "Anno per anno"]

INDICATORI.update({
    # ---------------- ACQUA ----------------
    "acqua_superficie": dict(
        nome="Acqua in superficie", ritardo=0, unita="% dell'area", palette="Blues", anni=(2017, None), base="month", modo="media",
        passi=PASSI_MENSILI, scala=300, vis=(0, 100),
        fonte="Dynamic World (Google, da Copernicus Sentinel-2)",
        immagine=lambda ee, i, f: media_collezione(ee, "GOOGLE/DYNAMICWORLD/V1", "label", i, f, 100,
                                                   trasforma=lambda img: img.eq(0)),
        demo=dict(base=1.2, ampiezza=0.08, picco=4, rumore=0.04, minimo=0,
                  geo=lambda la, lo: 0.4 + 8 * sum(_gauss(la, lo, a, b, r * r / 9000, r * r / 6000)
                                                   for a, b, r in LAGHI.values()) + 1.5 * padana(la, lo) * 0.3,
                  eventi=lambda la, lo, t: 0.8 if tra(t, "2022-05-01", "2022-10-31") else 1.0),
        spiegazione="""
**Che cosa misura.** La percentuale di territorio coperta d'acqua (laghi, fiumi, lagune, risaie allagate),
calcolata dalle immagini Sentinel-2 a 10 metri, classificate automaticamente da un modello di intelligenza
artificiale (Dynamic World).

**Come leggerla.** Nelle regioni con grandi laghi il valore è più alto. Nel tempo, un calo segnala siccità
o laghi che si ritirano; un aumento, piene o risaie allagate in primavera.

**Esempio da cercare.** L'estate 2022, quando il Po e molti laghi del Nord hanno toccato livelli record bassi.
""",
    ),
    "acqua_pioggia": dict(
        nome="Precipitazioni", ritardo=3, unita="mm", palette="YlGnBu", anni=(2017, None), base="month", modo="somma",
        passi=PASSI_MENSILI, scala=11132, vis=(0, 300), fonte="Copernicus ERA5-Land (ECMWF), medie mensili",
        immagine=lambda ee, i, f: media_collezione(ee, ERA5_MESE, "total_precipitation_sum", i, f, 1000),
        demo=dict(base=75, ampiezza=0.35, picco=11, rumore=0.35, minimo=0,
                  geo=lambda la, lo: 0.7 + 0.9 * alpi(la, lo) + 0.5 * appennino(la, lo) - 0.25 * sud(la, lo),
                  eventi=lambda la, lo, t: 0.45 if tra(t, "2022-01-01", "2022-08-31") else
                  (2.2 if tra(t, "2023-05-01", "2023-05-31") and 43.8 < la < 44.8 and lo > 11 else 1.0)),
        spiegazione="""
**Che cosa misura.** La pioggia (e la neve, come acqua) caduta nel periodo, in millimetri.
1 mm significa 1 litro d'acqua per metro quadrato.

**Da dove viene il dato.** È una "rianalisi": un modello meteorologico che combina miliardi di osservazioni
da satelliti, stazioni e palloni sonda per ricostruire il tempo di ogni giorno passato.

**Esempi da cercare.** La siccità del 2022 al Nord; l'alluvione in Emilia-Romagna di maggio 2023.
Per l'anno intero i mesi si sommano.
""",
    ),
    "acqua_suolo": dict(
        nome="Umidità del suolo", ritardo=3, unita="% del volume", palette="YlGnBu", anni=(2017, None), base="month", modo="media",
        passi=PASSI_MENSILI, scala=11132, vis=(5, 45), fonte="Copernicus ERA5-Land (ECMWF), medie mensili",
        immagine=lambda ee, i, f: media_collezione(ee, ERA5_MESE, "volumetric_soil_water_layer_1", i, f, 100),
        demo=dict(base=28, ampiezza=0.25, picco=2, rumore=0.06,
                  geo=lambda la, lo: 0.85 + 0.25 * alpi(la, lo) + 0.15 * padana(la, lo) - 0.2 * sud(la, lo),
                  eventi=lambda la, lo, t: 0.7 if tra(t, "2022-04-01", "2022-09-30") else 1.0),
        spiegazione="""
**Che cosa misura.** Quanta acqua c'è nei primi 7 cm di terreno, come percentuale del volume.

**Perché conta.** È il serbatoio da cui bevono le piante: quando scende sotto certe soglie le colture
soffrono e i boschi diventano più facili da incendiare. D'estate cala ovunque, al Sud molto di più.
""",
    ),
    # ---------------- FUOCO E FORESTE ----------------
    "fuoco_bruciato": dict(
        nome="Area bruciata", ritardo=2, unita="% del territorio", palette="YlOrRd", anni=(2017, None), base="month", modo="somma",
        passi=PASSI_MENSILI, scala=500, vis=(0, 5), fonte="NASA MODIS MCD64A1 (aree bruciate, 500 m)",
        # nel dataset i pixel NON bruciati sono "mascherati" (vuoti): vanno riempiti con 0,
        # altrimenti la media si fa solo sui pixel bruciati e risulta sempre 100%
        immagine=lambda ee, i, f: media_collezione(ee, "MODIS/061/MCD64A1", "BurnDate", i, f, 100,
                                                   trasforma=lambda img: img.unmask(0).gt(0)),
        demo=dict(base=0.02, ampiezza=0.95, picco=7.5, rumore=0.8, minimo=0,
                  geo=lambda la, lo: 0.2 + 3 * isole_e_sud_fuoco(la, lo),
                  eventi=lambda la, lo, t: (8 if tra(t, "2021-07-01", "2021-08-31") else
                                            4 if tra(t, "2017-07-01", "2017-08-31") else 1.0)),
        spiegazione="""
**Che cosa misura.** La percentuale di territorio in cui il satellite ha visto bruciare la vegetazione.
Per l'anno intero i mesi si sommano.

**Come lo vede il satellite.** Confronta le immagini prima e dopo: un'area bruciata diventa
improvvisamente scura e smette di riflettere la luce infrarossa come fa la vegetazione viva.

**Esempi da cercare.** L'estate 2021 (Montiferru in Sardegna, Sicilia, Aspromonte) e il 2017.
""",
    ),
    "foreste_ndvi": dict(
        nome="Vigore della vegetazione (NDVI)", ritardo=1, unita="indice da −1 a 1", palette="YlGn", anni=(2017, None),
        base="month", modo="media", passi=PASSI_MENSILI, scala=1000, vis=(0, 0.9),
        fonte="NASA MODIS MOD13A2 (indice di vegetazione, 1 km)",
        immagine=lambda ee, i, f: media_collezione(ee, "MODIS/061/MOD13A2", "NDVI", i, f, 0.0001),
        demo=dict(base=0.55, ampiezza=0.25, picco=5, rumore=0.03, massimo=0.95,
                  geo=lambda la, lo: 0.85 + 0.25 * appennino(la, lo) + 0.15 * alpi(la, lo) - 0.15 * sud(la, lo)
                  - 0.2 * citta(la, lo),
                  eventi=lambda la, lo, t: 0.85 if tra(t, "2022-06-01", "2022-09-30") else 1.0),
        spiegazione="""
**Che cosa misura.** Quanto è verde e attiva la vegetazione. Le foglie sane assorbono la luce rossa per la
fotosintesi e riflettono molto l'infrarosso vicino: l'NDVI confronta queste due luci.
NDVI = (infrarosso − rosso) / (infrarosso + rosso).

**Come leggerlo.** Sotto 0,2: suolo nudo, città, rocce. Sopra 0,6: boschi e colture rigogliose.
Sale in primavera, cala con la siccità estiva e dopo gli incendi.
""",
    ),
    "foreste_perdita": dict(
        nome="Bosco perso nell'anno", ritardo=0, unita="% dell'area", palette="Reds", anni=(2017, 2024), base="year", modo="media",
        passi=["Anno per anno"], scala=300, vis=(0, 2),
        fonte="Global Forest Change (Università del Maryland, da Landsat, 30 m)",
        immagine=lambda ee, i, f: ee.Image(HANSEN).select("lossyear").unmask(0)
        .eq(ee.Number(i.get("year")).subtract(2000)).multiply(100).rename("valore"),
        demo=dict(base=0.08, rumore=0.5, minimo=0,
                  geo=lambda la, lo: 0.3 + 1.5 * appennino(la, lo) + alpi(la, lo) + 2 * isole_e_sud_fuoco(la, lo),
                  eventi=lambda la, lo, t: (12 * _gauss(la, lo, 46.2, 11.8, 0.25, 0.8) + 1 if t.year in (2018, 2019) else 1.0)),
        spiegazione="""
**Che cosa misura.** La percentuale di area in cui, in quell'anno, la copertura degli alberi è sparita:
tagli, incendi, schianti da vento, parassiti. Il dato esiste solo una volta l'anno.

**Esempio da cercare.** La tempesta Vaia di fine ottobre 2018, che ha abbattuto milioni di alberi tra
Veneto, Trentino e Friuli: nella mappa del 2018-2019 il Nord-Est si accende.
""",
    ),
    # ---------------- CALORE ----------------
    "calore_giorno": dict(
        nome="Temperatura del suolo di giorno", ritardo=1, unita="°C", palette="Inferno", anni=(2017, None), base="month",
        modo="media", passi=PASSI_MENSILI, scala=1000, vis=(0, 50), fonte="NASA MODIS MOD11A2 (temperatura superficiale, 1 km)",
        immagine=lambda ee, i, f: media_collezione(ee, "MODIS/061/MOD11A2", "LST_Day_1km", i, f, 0.02, -273.15),
        demo=dict(modello="additivo", base=25, ampiezza=13, picco=7.3, rumore=1.2,
                  geo=lambda la, lo: 6 * sud(la, lo) - 9 * alpi(la, lo) - 4 * appennino(la, lo) + 3 * citta(la, lo),
                  eventi=lambda la, lo, t: 1 + 4 if tra(t, "2023-07-10", "2023-07-31") else 1.0),
        spiegazione="""
**Che cosa misura.** La temperatura della superficie (asfalto, tetti, campi, boschi) vista dal satellite
verso le 10:30 del mattino, in °C. Non è la temperatura dell'aria: d'estate l'asfalto può superare i 50 °C.

**Come lo misura.** Ogni corpo emette radiazione infrarossa termica, tanto più quanto è caldo:
il satellite la misura e la converte in temperatura.

**Da cercare.** Le isole di calore delle città, e l'ondata di caldo di luglio 2023.
""",
    ),
    "calore_notte": dict(
        nome="Temperatura del suolo di notte", ritardo=1, unita="°C", palette="Inferno", anni=(2017, None), base="month",
        modo="media", passi=PASSI_MENSILI, scala=1000, vis=(-10, 30), fonte="NASA MODIS MOD11A2 (temperatura superficiale, 1 km)",
        immagine=lambda ee, i, f: media_collezione(ee, "MODIS/061/MOD11A2", "LST_Night_1km", i, f, 0.02, -273.15),
        demo=dict(modello="additivo", base=10, ampiezza=9, picco=7.5, rumore=0.8,
                  geo=lambda la, lo: 4 * sud(la, lo) - 8 * alpi(la, lo) - 3 * appennino(la, lo) + 4 * citta(la, lo),
                  eventi=lambda la, lo, t: 1 + 3 if tra(t, "2023-07-10", "2023-07-31") else 1.0),
        spiegazione="""
**Che cosa misura.** La temperatura della superficie verso le 22:30.

**Perché è interessante.** Di notte l'isola di calore urbana si vede meglio: cemento e asfalto restituiscono
lentamente il calore accumulato di giorno, mentre campagne e boschi si raffreddano in fretta.
Le notti calde sono quelle che pesano di più sulla salute durante le ondate di calore.
""",
    ),
    "calore_aria": dict(
        nome="Temperatura dell'aria a 2 metri", ritardo=3, unita="°C", palette="Inferno", anni=(2017, None), base="month",
        modo="media", passi=PASSI_MENSILI, scala=11132, vis=(-10, 30), fonte="Copernicus ERA5-Land (ECMWF), medie mensili",
        immagine=lambda ee, i, f: media_collezione(ee, ERA5_MESE, "temperature_2m", i, f, 1, -273.15),
        demo=dict(modello="additivo", base=14, ampiezza=9, picco=7.4, rumore=0.6, trend=0.08,
                  geo=lambda la, lo: 4 * sud(la, lo) - 9 * alpi(la, lo) - 3 * appennino(la, lo),
                  eventi=lambda la, lo, t: 1 + 2.5 if tra(t, "2023-07-01", "2023-07-31") else 1.0),
        spiegazione="""
**Che cosa misura.** La temperatura media dell'aria a 2 metri dal suolo, quella dei bollettini meteo.

**Da dove viene il dato.** Dalla rianalisi ERA5-Land del servizio Copernicus per il cambiamento climatico,
che ricostruisce il clima passato combinando un modello con le osservazioni.
Confrontando gli anni si vede il riscaldamento in corso.
""",
    ),
    # ---------------- NEVE ----------------
    "neve_copertura": dict(
        nome="Copertura nevosa", ritardo=1, unita="% dell'area", palette="Blues", anni=(2017, None), base="month", modo="media",
        passi=PASSI_MENSILI, scala=500, vis=(0, 100), fonte="NASA MODIS MOD10A1 (copertura nevosa giornaliera, 500 m)",
        immagine=lambda ee, i, f: media_collezione(ee, "MODIS/061/MOD10A1", "NDSI_Snow_Cover", i, f, 1,
                                                   trasforma=lambda img: img.updateMask(img.lte(100))),
        demo=dict(base=8, ampiezza=1.0, picco=1.5, rumore=0.25, minimo=0, massimo=100,
                  geo=lambda la, lo: 0.2 + 6 * alpi(la, lo) + 1.5 * appennino(la, lo),
                  eventi=lambda la, lo, t: 0.5 if tra(t, "2021-12-01", "2022-03-31") else 1.0),
        spiegazione="""
**Che cosa misura.** In media, quanta parte del territorio è coperta di neve nel periodo, in percentuale.

**Come la riconosce il satellite.** La neve è molto chiara nella luce visibile ma assorbe l'infrarosso a onde
corte, al contrario delle nuvole: confrontando le due bande (indice NDSI) si distingue la neve dalle nuvole.

**Da cercare.** L'inverno 2021-2022, con pochissima neve sulle Alpi: la stessa siccità che l'estate dopo
ha prosciugato il Po.
""",
    ),
    "neve_acqua": dict(
        nome="Neve al suolo (equivalente in acqua)", ritardo=3, unita="mm", palette="PuBu", anni=(2017, None), base="month",
        modo="media", passi=PASSI_MENSILI, scala=11132, vis=(0, 300), fonte="Copernicus ERA5-Land (ECMWF), medie mensili",
        immagine=lambda ee, i, f: media_collezione(ee, ERA5_MESE, "snow_depth_water_equivalent", i, f, 1000),
        demo=dict(base=12, ampiezza=1.0, picco=2.5, rumore=0.25, minimo=0,
                  geo=lambda la, lo: 0.05 + 12 * alpi(la, lo) + 1.2 * appennino(la, lo),
                  eventi=lambda la, lo, t: 0.45 if tra(t, "2021-12-01", "2022-04-30") else 1.0),
        spiegazione="""
**Che cosa misura.** Quanta acqua otterresti sciogliendo tutta la neve al suolo, in millimetri.

**Perché conta.** La neve è una riserva d'acqua: si accumula d'inverno e si scioglie in primavera ed estate,
alimentando fiumi, laghi e centrali idroelettriche. Poca neve oggi significa fiumi più bassi tra qualche mese.
""",
    ),
    # ---------------- LUCI NOTTURNE ----------------
    "luci_notte": dict(
        nome="Luminosità notturna", ritardo=2, unita="nW/cm²/sr", palette="Magma", anni=(2017, None), base="month", modo="media",
        passi=PASSI_MENSILI, scala=500, vis=(0, 60), fonte="NOAA VIIRS DNB, composizioni mensili",
        immagine=lambda ee, i, f: media_collezione(ee, "NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG", "avg_rad", i, f),
        demo=dict(base=4, ampiezza=0.05, picco=12, rumore=0.06, trend=-0.01, minimo=0,
                  geo=lambda la, lo: 0.3 + 1.2 * padana(la, lo) + 6 * citta(la, lo, 0.06),
                  eventi=lambda la, lo, t: 0.9 if tra(t, "2020-03-09", "2020-05-03") else 1.0),
        spiegazione="""
**Che cosa misura.** Quanta luce artificiale sale verso lo spazio di notte, misurata da un sensore
così sensibile da vedere una singola nave illuminata in mare aperto.

**Come leggerla.** Disegna dove viviamo e lavoriamo: città, autostrade, porti, aree industriali.
Nel tempo mostra l'espansione urbana, il passaggio ai LED e l'inquinamento luminoso che cancella le stelle.
""",
    ),
})


# ---------------------------------------------------------------------------
# Indicatori aggiunti: polveri sottili, mare, laghi, superficie costruita
# ---------------------------------------------------------------------------


def _ndci_laghi(ee, inizio, fine):
    """Indice di clorofilla (NDCI) calcolato solo sui pixel d'acqua di Sentinel-2, senza nuvole."""
    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterDate(inizio, fine)
           .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40)))

    def indice(img):
        acqua = img.select("SCL").eq(6)
        return img.normalizedDifference(["B5", "B4"]).updateMask(acqua).rename("ndci")

    vuota = ee.Image.constant(0).updateMask(ee.Image.constant(0)).rename("ndci")
    return ee.Image(ee.Algorithms.If(col.size().gt(0), col.map(indice).mean(), vuota)).rename("valore")


INDICATORI.update({
    "aria_pm25": dict(
        nome="PM2.5 – polveri sottili", ritardo=0, unita="µg/m³", palette="YlOrBr", anni=(2017, None), base="month",
        modo="media", passi=["Mese per mese", "Stagione per stagione", "Anno per anno"], scala=44528, vis=(0, 40),
        fonte="Copernicus CAMS (servizio di monitoraggio dell'atmosfera), analisi quasi in tempo reale",
        immagine=lambda ee, i, f: media_collezione(ee, "ECMWF/CAMS/NRT", "particulate_matter_d_less_than_25_um_surface",
                                                   i, f, 1e9),
        demo=dict(base=14, ampiezza=0.45, picco=1, rumore=0.08, trend=-0.02,
                  geo=lambda la, lo: 0.55 + 1.4 * padana(la, lo) + 0.3 * citta(la, lo)),
        spiegazione="""
**Che cosa misura.** La concentrazione di particelle sospese con diametro inferiore a 2,5 millesimi di millimetro,
in microgrammi per metro cubo, vicino al suolo. Sono le polveri più pericolose per la salute perché arrivano
fino agli alveoli polmonari.

**Da dove vengono.** Riscaldamento (soprattutto a legna), traffico, industria, agricoltura e allevamenti: l'ammoniaca
dei campi reagisce in aria con gli ossidi di azoto e forma particelle "secondarie".

**Da dove viene il dato.** Dal servizio Copernicus per l'atmosfera (CAMS), che unisce misure da satellite e un
modello chimico. La risoluzione è di circa 40 km: mostra le grandi aree, non la singola strada.
""",
    ),
    "mare_temperatura": dict(
        nome="Temperatura del mare in superficie", ritardo=0, unita="°C", palette="Inferno", anni=(2017, None),
        base="month", modo="media", passi=["Mese per mese", "Stagione per stagione", "Anno per anno"], scala=27830,
        vis=(12, 30), livelli=["Mari"], fonte="NOAA OISST v2.1 (satelliti e boe, 25 km)",
        immagine=lambda ee, i, f: media_collezione(ee, "NOAA/CDR/OISST/V2_1", "sst", i, f, 0.01),
        demo=dict(modello="additivo", base=19.5, ampiezza=5.5, picco=8.3, rumore=0.35, trend=0.12,
                  geo=lambda la, lo: 2.2 * sud(la, lo) - 1.5 * (1 if la > 44.5 else 0),
                  eventi=lambda la, lo, t: 1 + 2.2 if tra(t, "2024-06-15", "2024-09-15") or tra(t, "2023-07-01", "2023-08-31") else 1.0),
        spiegazione="""
**Che cosa misura.** La temperatura dei primi centimetri d'acqua del mare, combinando satelliti a infrarossi,
navi e boe.

**Perché conta.** Il Mediterraneo si sta scaldando più in fretta della media degli oceani. Le "ondate di calore marine"
mettono in crisi praterie di posidonia, pesci e coralli, e un mare più caldo alimenta piogge più intense in autunno.

**Da cercare.** Le estati 2023 e 2024, con il mare oltre i 28–30 °C in molte zone.
""",
    ),
    "acqua_laghi_ndci": dict(
        nome="Clorofilla nei laghi (NDCI, sperimentale)", ritardo=0, unita="indice", palette="Greens", anni=(2018, None),
        base="month", modo="media", passi=["Mese per mese", "Stagione per stagione", "Anno per anno"], scala=100,
        vis=(-0.2, 0.3), livelli=["Province"], fonte="Copernicus Sentinel-2 (10–20 m), solo pixel d'acqua senza nuvole",
        immagine=_ndci_laghi,
        demo=dict(base=0.03, ampiezza=1.5, picco=7.5, rumore=0.6,
                  geo=lambda la, lo: 0.4 + 3 * sum(_gauss(la, lo, a, b, 0.02, 0.03) for a, b, r in LAGHI.values())),
        spiegazione="""
**Che cosa misura.** Un indice di quanta clorofilla, cioè quante alghe, c'è nell'acqua di laghi e lagune.
Confronta la luce rossa, assorbita dalla clorofilla, con quella del "red edge" a 705 nm, riflessa dalle alghe.

**Come leggerlo.** Valori più alti significano più alghe: d'estate, con caldo e nutrienti dall'agricoltura, alcuni
laghi "fioriscono" e l'acqua diventa verde. È un indice relativo, non una concentrazione in mg/m³.

**Attenzione: sperimentale.** Funziona solo dove c'è abbastanza acqua visibile, quindi le province senza laghi
restano vuote. Su fiumi stretti e acque basse può essere disturbato dal fondale.
""",
    ),
    "territorio_costruito": dict(
        nome="Superficie costruita", ritardo=0, unita="% dell'area", palette="Purples", anni=(2017, None), base="year",
        modo="media", passi=["Anno per anno"], scala=300, vis=(0, 40),
        fonte="Dynamic World (Google, da Copernicus Sentinel-2, 10 m)",
        immagine=lambda ee, i, f: media_collezione(ee, "GOOGLE/DYNAMICWORLD/V1", "label", i, f, 100,
                                                   trasforma=lambda img: img.eq(6)),
        demo=dict(base=6, rumore=0.03, trend=0.01, minimo=0,
                  geo=lambda la, lo: 0.4 + 1.6 * padana(la, lo) + 5 * citta(la, lo, 0.05)),
        spiegazione="""
**Che cosa misura.** La percentuale di territorio occupata da edifici, strade e altre superfici costruite,
riconosciuta automaticamente nelle immagini Sentinel-2 da un modello di intelligenza artificiale.

**Perché conta.** Il suolo coperto dal cemento non assorbe più la pioggia, non produce cibo e non ospita vita:
è il "consumo di suolo". Cresce poco ogni anno, ma quasi mai torna indietro.

**Attenzione.** È una stima automatica: serre, cave e suoli nudi possono essere confusi con il costruito.
Per i dati ufficiali italiani il riferimento è il rapporto annuale di ISPRA.
""",
    ),
})

# Come confrontare con il "normale" (media dello stesso periodo nel 2019–2023):
# "%" = variazione percentuale, "assoluta" = differenza nella stessa unità (es. °C)
ANNI_NORMALE = (2019, 2023)
for _id, _ind in INDICATORI.items():
    _ind.setdefault("livelli", ["Regioni", "Province"])
    _ind.setdefault("anomalia", "assoluta" if (_ind["demo"].get("modello") == "additivo"
                                               or _id in ("fuoco_bruciato", "foreste_ndvi", "foreste_perdita",
                                                          "neve_copertura", "acqua_laghi_ndci", "acqua_superficie",
                                                          "territorio_costruito", "aria_o3", "aria_ch4", "aria_so2")) else "%")
    _ind.setdefault("palette_anomalia", "BrBG" if _id.startswith(("acqua", "neve")) or _id == "foreste_ndvi" else "RdBu_r")

# ---------------------------------------------------------------------------
# Moduli (pagine dell'app)
# ---------------------------------------------------------------------------

MODULI = [
    dict(id="aria", nome="Aria", icona="🌫️", indicatori=[f"aria_{g}" for g in _ARIA_GAS] + ["aria_pm25"], luoghi=CITTA,
         titolo="La chimica dell'aria",
         descrizione="Biossido di azoto, polveri sottili, metano, ozono e altri gas misurati dai satelliti."),
    dict(id="acqua", nome="Acqua", icona="💧",
         indicatori=["acqua_superficie", "acqua_pioggia", "acqua_suolo", "acqua_laghi_ndci"],
         luoghi=LAGHI, titolo="Laghi, fiumi e siccità",
         descrizione="Acqua in superficie, piogge, umidità del suolo e alghe nei laghi: dove manca e dove abbonda."),
    dict(id="mare", nome="Mare", icona="🌊", indicatori=["mare_temperatura"], luoghi=MARI,
         titolo="Il Mediterraneo che si scalda", descrizione="La temperatura dei mari italiani, mese per mese."),
    dict(id="fuoco", nome="Fuoco e foreste", icona="🔥", indicatori=["fuoco_bruciato", "foreste_ndvi", "foreste_perdita"],
         luoghi=FORESTE, titolo="Incendi e boschi", descrizione="Aree bruciate, salute della vegetazione e boschi perduti."),
    dict(id="calore", nome="Calore", icona="🌡️", indicatori=["calore_giorno", "calore_notte", "calore_aria"],
         luoghi=CITTA, titolo="Il caldo visto dallo spazio",
         descrizione="Temperature del suolo e dell'aria, isole di calore e ondate di caldo."),
    dict(id="neve", nome="Neve", icona="❄️", indicatori=["neve_copertura", "neve_acqua"], luoghi=MONTAGNE,
         titolo="Neve e riserve d'acqua", descrizione="Quanta neve copre le montagne e quanta acqua contiene."),
    dict(id="luci", nome="Città e territorio", icona="🌃", indicatori=["luci_notte", "territorio_costruito"], luoghi=CITTA,
         titolo="L'Italia costruita e illuminata",
         descrizione="Le luci della notte e il suolo coperto da edifici e strade, visti dallo spazio."),
]

# ---------------------------------------------------------------------------
# Storie: con un clic portano la mappa sull'indicatore e sul periodo giusti.
# Sono il punto di partenza per i contenuti di divulgazione.
# ---------------------------------------------------------------------------

STORIE = {
    "aria": [
        dict(titolo="Il lockdown del 2020", indicatore="aria_no2", anno=2020, stagione="Primavera (mar–mag)",
             testo="Nella primavera 2020 il traffico crolla: confronta la Pianura Padana con la stessa stagione del 2019.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, chimica, educazione civica",
                         obiettivi="Collegare le attività umane alla qualità dell'aria; leggere una mappa a colori.",
                         domande=["Che cosa succede al traffico durante un lockdown?",
                                  "Perché l'NO₂ cala subito, mentre la CO₂ nell'atmosfera no?",
                                  "Quali regioni cambiano di più? Perché proprio quelle?"],
                         attivita=["Apri la mappa della primavera 2020 e poi quella del 2019: annota tre differenze.",
                                   "Attiva «Differenza dal normale» e trova le tre province con il calo maggiore.",
                                   "Scrivi la reazione chimica che forma l'NO₂ e indica da dove arriva l'azoto."])),
        dict(titolo="L'inverno in Pianura Padana", indicatore="aria_no2", anno=2024, stagione="Inverno (dic–feb)",
             testo="D'inverno l'aria ferma e i riscaldamenti intrappolano l'NO₂ nella valle del Po.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, geografia",
                         obiettivi="Capire l'inversione termica e il ruolo della geografia nell'inquinamento.",
                         domande=["Perché la Pianura Padana è tra le aree più inquinate d'Europa?",
                                  "Che cos'è l'inversione termica?", "Perché d'estate i valori scendono?"],
                         attivita=["Confronta inverno ed estate dello stesso anno con l'animazione «Stagione per stagione».",
                                   "Disegna la Pianura Padana circondata da Alpi e Appennino e indica dove ristagna l'aria.",
                                   "Cerca il tuo comune nella scheda «Città e luoghi» e descrivi il suo andamento."])),
        dict(titolo="Lo zolfo dell'Etna", indicatore="aria_so2", anno=2021, stagione="Primavera (mar–mag)",
             testo="Nel 2021 l'Etna ha avuto decine di fontane di lava: l'SO₂ vulcanico domina la Sicilia.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze della Terra, chimica",
                         obiettivi="Riconoscere le fonti naturali di inquinanti; conoscere i gas vulcanici.",
                         domande=["Quali gas emette un vulcano?", "Che cosa diventa l'SO₂ quando incontra l'acqua?",
                                  "Perché il segnale si vede anche lontano dal vulcano?"],
                         attivita=["Trova sulla mappa la provincia con il valore più alto.",
                                   "Scrivi la reazione dell'SO₂ con acqua e ossigeno che porta alle piogge acide.",
                                   "Confronta la primavera 2021 con quella del 2019."])),
        dict(titolo="Le polveri dell'inverno", indicatore="aria_pm25", anno=2024, stagione="Inverno (dic–feb)",
             testo="Stufe a legna, traffico e aria ferma: d'inverno le polveri sottili si accumulano in Pianura Padana.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, educazione alla salute, educazione civica",
                         obiettivi="Conoscere il particolato e i suoi effetti sulla salute.",
                         domande=["Quanto è piccola una particella di 2,5 micrometri rispetto a un capello?",
                                  "Da quali attività quotidiane vengono le polveri?", "Che cosa possiamo fare noi?"],
                         attivita=["Confronta il tuo comune con la media italiana nella carta d'identità ambientale.",
                                   "Calcola quante particelle da 2,5 µm stanno affiancate nello spessore di un capello (70 µm).",
                                   "Prepara un cartellone con tre azioni per ridurre le polveri."])),
    ],
    "acqua": [
        dict(titolo="La grande siccità del 2022", indicatore="acqua_pioggia", anno=2022, stagione="Tutto l'anno",
             testo="Il 2022 è stato uno degli anni più secchi mai registrati al Nord: il Po ha toccato minimi storici.",
             scuola=dict(eta="11–18 anni", durata="1–2 ore", materie="Geografia, scienze, educazione civica",
                         obiettivi="Capire il ciclo dell'acqua e gli effetti di una siccità su agricoltura ed energia.",
                         domande=["Da dove arriva l'acqua del Po d'estate?", "Che legame c'è tra neve d'inverno e fiumi d'estate?",
                                  "Chi ha sofferto di più per la siccità?"],
                         attivita=["Attiva «Differenza dal normale»: di quanto è mancata la pioggia nella tua regione?",
                                   "Apri la sezione Neve, inverno 2022, e collega i due fenomeni.",
                                   "Guarda il Delta del Po nella scheda «Città e luoghi»."])),
        dict(titolo="L'alluvione in Emilia-Romagna", indicatore="acqua_pioggia", anno=2023, stagione="Primavera (mar–mag)",
             testo="A maggio 2023 piogge eccezionali hanno fatto esondare decine di fiumi in Romagna.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Geografia, scienze, educazione civica",
                         obiettivi="Collegare eventi estremi, suolo e territorio; conoscere la protezione civile.",
                         domande=["Perché un suolo molto secco assorbe male la pioggia?",
                                  "Che ruolo ha il cemento nelle alluvioni?", "Che cosa fa la protezione civile?"],
                         attivita=["Confronta la primavera 2023 con il normale.",
                                   "Apri la superficie costruita della stessa regione.",
                                   "Prepara il piano di emergenza della tua classe."])),
        dict(titolo="Il suolo assetato", indicatore="acqua_suolo", anno=2022, stagione="Estate (giu–ago)",
             testo="L'umidità del suolo nell'estate 2022: il serbatoio da cui bevono le piante era quasi vuoto.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, agraria",
                         obiettivi="Capire il suolo come serbatoio d'acqua per le piante.",
                         domande=["Dove va l'acqua della pioggia dopo che cade?", "Perché d'estate il suolo si secca?",
                                  "Che cosa succede alle colture?"],
                         attivita=["Esperimento: misura quanta acqua assorbono terriccio, sabbia e argilla.",
                                   "Confronta l'estate 2022 con il normale sulla mappa.",
                                   "Apri l'NDVI della stessa estate nella sezione Fuoco e foreste."])),
    ],
    "mare": [
        dict(titolo="Il Mediterraneo che scotta", indicatore="mare_temperatura", anno=2024, stagione="Estate (giu–ago)",
             testo="Nell'estate 2024 molti mari italiani hanno superato i 28 °C per settimane: un'ondata di calore marina.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, geografia",
                         obiettivi="Capire il riscaldamento del mare e le sue conseguenze sugli ecosistemi.",
                         domande=["Perché il mare si scalda più lentamente della terra?",
                                  "Che cosa succede alla posidonia e ai pesci con l'acqua troppo calda?",
                                  "Che legame c'è tra mare caldo e piogge intense?"],
                         attivita=["Attiva «Differenza dal normale» e trova il mare più caldo del solito.",
                                   "Con l'animazione «Anno per anno» osserva la tendenza dal 2017 a oggi.",
                                   "Confronta il Golfo di Napoli con l'Alto Adriatico nella scheda dei luoghi."])),
    ],
    "fuoco": [
        dict(titolo="L'estate di fuoco 2021", indicatore="fuoco_bruciato", anno=2021, stagione="Estate (giu–ago)",
             testo="Montiferru in Sardegna, Sicilia, Aspromonte: una delle peggiori stagioni di incendi degli ultimi anni.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, educazione civica",
                         obiettivi="Capire il triangolo del fuoco e i fattori che favoriscono gli incendi.",
                         domande=["Quali sono i tre elementi del triangolo del fuoco?",
                                  "Perché caldo e siccità aumentano il rischio?", "Quanti incendi sono causati dall'uomo?"],
                         attivita=["Trova le tre province con più territorio bruciato.",
                                   "Apri l'umidità del suolo della stessa estate e cerca un collegamento.",
                                   "Guarda Montiferru nella scheda «Città e luoghi»."])),
        dict(titolo="La tempesta Vaia", indicatore="foreste_perdita", anno=2018, stagione="Tutto l'anno",
             testo="A fine ottobre 2018 venti fino a 200 km/h abbattono milioni di alberi tra Veneto, Trentino e Friuli.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, geografia",
                         obiettivi="Capire gli eventi estremi e il ruolo dei boschi di montagna.",
                         domande=["Che cosa protegge un bosco di montagna?", "Che cosa succede dopo uno schianto di alberi?",
                                  "Quanto tempo serve perché un bosco ricresca?"],
                         attivita=["Confronta la mappa del 2018 con quella del 2017.",
                                   "Guarda l'Altopiano di Asiago nella scheda dei luoghi.",
                                   "Ricerca: che cos'è il bostrico e perché è arrivato dopo Vaia?"])),
    ],
    "calore": [
        dict(titolo="Luglio 2023", indicatore="calore_aria", anno=2023, stagione="Estate (giu–ago)",
             testo="L'ondata di caldo di luglio 2023 ha battuto record in mezza Italia.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, geografia, educazione alla salute",
                         obiettivi="Distinguere meteo e clima; leggere una differenza dal normale.",
                         domande=["Che differenza c'è tra un'estate calda e il riscaldamento globale?",
                                  "Perché il caldo è pericoloso per la salute?", "Quali zone soffrono di più?"],
                         attivita=["Attiva «Differenza dal normale» e trova la regione più calda del solito.",
                                   "Con l'animazione «Anno per anno» osserva le estati dal 2017.",
                                   "Prepara tre consigli per proteggersi dal caldo."])),
        dict(titolo="Le notti calde delle città", indicatore="calore_notte", anno=2024, stagione="Estate (giu–ago)",
             testo="Di notte asfalto e cemento restituiscono il calore: l'isola di calore urbana si vede meglio.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, tecnologia, educazione civica",
                         obiettivi="Capire l'isola di calore urbana e le soluzioni (verde, materiali chiari).",
                         domande=["Perché la città resta calda di notte?", "Che cosa fa un albero per rinfrescare?",
                                  "Come si potrebbe raffreddare la tua città?"],
                         attivita=["Confronta Milano con un comune di campagna vicino nella scheda dei luoghi.",
                                   "Esperimento: misura con un termometro superfici chiare e scure al sole.",
                                   "Disegna una piazza della tua città ripensata contro il caldo."])),
    ],
    "neve": [
        dict(titolo="L'inverno senza neve", indicatore="neve_copertura", anno=2022, stagione="Inverno (dic–feb)",
             testo="L'inverno 2021-2022 è stato avarissimo di neve sulle Alpi: la siccità del 2022 è iniziata qui.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Scienze, geografia",
                         obiettivi="Capire la neve come riserva d'acqua.",
                         domande=["Perché la neve è una riserva d'acqua?", "Che cosa succede ai fiumi se nevica poco?",
                                  "Come distingue il satellite la neve dalle nuvole?"],
                         attivita=["Confronta l'inverno 2022 con il normale.",
                                   "Segui il Monte Rosa nella scheda dei luoghi dal 2017 a oggi.",
                                   "Collega questa storia con la siccità del 2022 nella sezione Acqua."])),
    ],
    "luci": [
        dict(titolo="L'Italia di notte", indicatore="luci_notte", anno=2024, stagione="Tutto l'anno",
             testo="Città, autostrade e porti disegnano la mappa di dove viviamo e lavoriamo.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Geografia, scienze, educazione civica",
                         obiettivi="Leggere la distribuzione della popolazione; conoscere l'inquinamento luminoso.",
                         domande=["Perché alcune zone sono buie?", "Che cos'è l'inquinamento luminoso?",
                                  "Da dove puoi vedere la Via Lattea vicino a te?"],
                         attivita=["Trova le cinque province più luminose e confrontale con quelle più popolose.",
                                   "Cerca il tuo comune e confrontalo con un comune di montagna.",
                                   "Osservazione: conta le stelle visibili dal cortile della scuola."])),
        dict(titolo="Il cemento che avanza", indicatore="territorio_costruito", anno=2024, stagione="Tutto l'anno",
             testo="La superficie costruita cresce poco ogni anno, soprattutto intorno alle città e lungo le coste.",
             scuola=dict(eta="11–18 anni", durata="1 ora", materie="Geografia, educazione civica",
                         obiettivi="Capire il consumo di suolo e le sue conseguenze.",
                         domande=["Perché il suolo è una risorsa non rinnovabile?", "Che cosa succede alla pioggia sul cemento?",
                                  "Dove si costruisce di più?"],
                         attivita=["Trova le tre province con la percentuale costruita più alta.",
                                   "Con l'animazione «Anno per anno» osserva dal 2017 a oggi.",
                                   "Leggi il rapporto ISPRA sul consumo di suolo del tuo comune."])),
    ],
}
