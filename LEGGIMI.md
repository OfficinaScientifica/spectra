# 🛰️ SPECTRA

**S**atellite **P**latform for **E**nvironmental **C**hemistry, **T**racking and **R**egional **A**nalysis
un progetto Officina Scientifica · in italiano e in inglese

L'Italia vista dai satelliti, regione per regione, comune per comune, mese per mese.

## Che cosa contiene

| Sezione | Indicatori | Dati |
| --- | --- | --- |
| 🌫️ Aria | NO₂, PM2.5, metano, ozono, SO₂, CO, formaldeide | Copernicus Sentinel-5P, Copernicus CAMS |
| 💧 Acqua | acqua in superficie, precipitazioni, umidità del suolo, clorofilla nei laghi (sperimentale) | Dynamic World, Copernicus ERA5-Land, Sentinel-2 |
| 🌊 Mare | temperatura del mare in superficie (9 zone di mare) | NOAA OISST |
| 🔥 Fuoco e foreste | area bruciata, vigore della vegetazione (NDVI), bosco perso | NASA MODIS, Global Forest Change |
| 🌡️ Calore | temperatura del suolo di giorno e di notte, temperatura dell'aria | NASA MODIS, Copernicus ERA5-Land |
| ❄️ Neve | copertura nevosa, neve al suolo in equivalente d'acqua | NASA MODIS, Copernicus ERA5-Land |
| 🌃 Città e territorio | luminosità notturna, superficie costruita | NOAA VIIRS, Dynamic World |

Ogni sezione ha: numeri chiave dell'ultimo mese completo, storie con un clic e cinque schede:
**Mappa** (valori o differenza dal normale 2019–2023), **Animazione**, **Città e luoghi** (7.896 comuni),
**Condividi** (immagini PNG e GIF animate per i social) e **La scienza**.

Pagine speciali:
- **🏘️ Il tuo comune**: la carta d'identità ambientale di ogni comune, con link condivisibile
  (es. `.../comune?nome=Bergamo%20(BG)`) e immagine scaricabile.
- **🎒 Per la scuola**: 15 schede didattiche, una per storia, stampabili.
- **⚙️ Area tecnica** (icona in fondo alla barra laterale): fonte dei dati, collegamento a Earth Engine, verifica dei dataset,
  dati precalcolati. Si può proteggere con `admin_password` nei Secrets.

## File

| File | A cosa serve |
| --- | --- |
| `app.py` | Avvio, menu, pagina iniziale, area tecnica |
| `interfaccia.py` | Stile, lingua, mappe, grafici, pagina di ogni sezione |
| `pagine.py` | Carta d'identità del comune e kit per le scuole |
| `moduli.py` | **Sezioni, indicatori, dataset, colori, spiegazioni, storie e schede didattiche** |
| `traduzioni.py` | Testi in inglese |
| `motore.py` | Calcoli: periodi, normale, dati dimostrativi, Earth Engine, file precalcolati |
| `esporta.py` | Immagini e GIF per i social |
| `prepara_dati.py` | Precalcola i dati reali in `dati/` |
| `confini/` | Regioni, province, comuni (ISTAT via openpolis/geojson-italy, CC BY) e zone di mare (approssimate) |
| `dati/` | Dati reali precalcolati |
| `.streamlit/config.toml` | Tema scuro |
| `.github/workflows/aggiorna-dati.yml` | Calcolo automatico dei dati su GitHub |

## Collegare Earth Engine (app online)

Nei Secrets dell'app su Streamlit Community Cloud:

```toml
gee_service_account_json = '''
{ ...tutto il contenuto del file JSON della chiave... }
'''
# facoltativo: password per l'area tecnica
admin_password = "scegli-una-password"
```

L'ID del progetto viene letto dalla chiave. **Non caricare mai la chiave su GitHub.**

## Dati precalcolati e aggiornamento automatico

1. Nel repository GitHub: *Settings → Secrets and variables → Actions → New repository secret*:
   `GEE_PROJECT` (l'ID del progetto) e `GEE_SERVICE_ACCOUNT_JSON` (il contenuto del file JSON).
2. Scheda *Actions* → "Aggiorna dati" → *Run workflow*.
3. Ogni avvio lavora al massimo 5 ore e salva quello che ha calcolato; quello dopo riprende da lì.
   Ogni notte riparte da solo: dopo alcune notti i dati sono completi e da allora l'aggiornamento dura pochi minuti.
   Il giorno 5 di ogni mese ricalcola anche gli ultimi mesi.

Dal tuo computer, dopo `earthengine authenticate`:

```
python prepara_dati.py --progetto ID-PROGETTO --verifica                  # prova tutti i dataset
python prepara_dati.py --progetto ID-PROGETTO --indicatori aria_no2       # un indicatore
```

## Modificare i contenuti

- **Indicatore nuovo**: in `moduli.py` copia un indicatore simile e cambia dataset, unità, colori e spiegazione;
  aggiungi la traduzione in `traduzioni.py` (`INDICATORI_EN`).
- **Storia o scheda didattica**: in `moduli.py`, elenco `STORIE`; titolo e testo inglese in `traduzioni.py` (`STORIE_EN`).
- **Testi dell'interfaccia in inglese**: dizionario `UI` in `traduzioni.py`.

## Limiti

- Risoluzioni da 10 m (Sentinel-2) a circa 40 km (CAMS): regioni, province e grandi luoghi, non singoli edifici.
- Con nuvole o neve i satelliti ottici non misurano: alcuni periodi possono mancare.
- L'ozono è la colonna totale, quasi tutta stratosferica. La clorofilla nei laghi è sperimentale.
- Le zone di mare sono disegnate a mano e approssimate.
- Earth Engine è gratuito per uso non commerciale.

Dati: Copernicus (Unione europea / ESA / ECMWF), NASA, NOAA, Università del Maryland, Google.
