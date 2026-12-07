# 🛰️ SPECTRA

**S**atellite **P**latform for **E**nvironmental **C**hemistry, **T**racking and **R**egional **A**nalysis
un progetto Officina Scientifica

L'Italia vista dai satelliti, regione per regione e mese per mese. Sei sezioni:

| Sezione | Indicatori | Dati |
| --- | --- | --- |
| 🌫️ Aria | NO₂, metano, ozono, SO₂, CO, formaldeide | Copernicus Sentinel-5P |
| 💧 Acqua | acqua in superficie, precipitazioni, umidità del suolo | Dynamic World (Sentinel-2), Copernicus ERA5-Land |
| 🔥 Fuoco e foreste | area bruciata, vigore della vegetazione (NDVI), bosco perso | NASA MODIS, Global Forest Change |
| 🌡️ Calore | temperatura del suolo di giorno e di notte, temperatura dell'aria | NASA MODIS, Copernicus ERA5-Land |
| ❄️ Neve | copertura nevosa, neve al suolo in equivalente d'acqua | NASA MODIS, Copernicus ERA5-Land |
| 🌃 Luci notturne | luminosità notturna | NOAA VIIRS |

Ogni sezione ha: i **numeri chiave** dell'ultimo mese, le **storie** da esplorare con un clic e quattro schede:
**Mappa** (regioni o province a livelli di colore), **Animazione** (giorno, settimana, mese, stagione o anno),
**Città e luoghi** (cerca uno qualsiasi dei 7.896 comuni) e **La scienza** (la spiegazione).

## File del progetto

| File | A cosa serve |
| --- | --- |
| `app.py` | Avvio dell'app, pagina iniziale e menu |
| `interfaccia.py` | Mappe, grafici e pagina di ogni sezione |
| `moduli.py` | **Le sezioni e gli indicatori**: dati usati, colori, spiegazioni. È il file da modificare per aggiungere o cambiare contenuti |
| `motore.py` | Calcoli: periodi, dati dimostrativi, Earth Engine, file precalcolati |
| `prepara_dati.py` | Precalcola i dati reali e li salva in `dati/` |
| `confini/` | Confini di regioni e province e elenco dei comuni con coordinate (ISTAT, tramite openpolis/geojson-italy, licenza CC BY) |
| `.streamlit/config.toml` | Colori del tema scuro |
| `dati/` | Dati reali precalcolati (creati da `prepara_dati.py`) |
| `.github/workflows/aggiorna-dati.yml` | Aggiornamento automatico mensile dei dati su GitHub |

## Le tre fonti di dati

1. **Dimostrativa**: valori inventati ma plausibili, per provare l'interfaccia senza alcun account.
2. **Precalcolati**: i file in `dati/`. L'app li legge per primi: è veloce anche con molti visitatori
   e non consuma le quote di Earth Engine. Funziona anche senza Earth Engine collegato.
3. **Earth Engine al momento**: per ciò che manca nei file (e per i passi giornalieri e settimanali dell'aria).

## Provarla sul tuo computer

```
pip install -r requirements.txt
streamlit run app.py
```

## Collegare Earth Engine

1. Registra un progetto Google Cloud per uso non commerciale: https://code.earthengine.google.com/register
2. Crea un account di servizio con i ruoli *Earth Engine Resource Viewer* e *Service Usage Consumer*,
   e scarica la sua chiave JSON. **Non caricare mai la chiave su GitHub.**
3. Nei *Secrets* dell'app su Streamlit Community Cloud (⋮ → Settings → Secrets):

```toml
gee_project = "id-del-progetto"
gee_service_account_json = '''
{ ...tutto il contenuto del file JSON della chiave... }
'''
```

## Prima prova dei dati reali: la verifica

Alcuni dataset di Earth Engine cambiano nome quando escono nuove versioni (soprattutto Global Forest Change,
in `moduli.py` alla voce `HANSEN`). Sul tuo computer, dopo `earthengine authenticate`:

```
python prepara_dati.py --progetto id-del-progetto --verifica
```

Per ogni indicatore stampa ✅ con i valori minimi e massimi, oppure ❌ con l'errore.

## Precalcolare i dati

```
python prepara_dati.py --progetto id-del-progetto                         # tutto (richiede ore)
python prepara_dati.py --progetto id-del-progetto --indicatori aria_no2    # un solo indicatore
```

Poi carica la cartella `dati/` su GitHub.

**In automatico:** nel repository GitHub, *Settings → Secrets and variables → Actions*, aggiungi
`GEE_PROJECT` e `GEE_SERVICE_ACCOUNT_JSON`. Il giorno 5 di ogni mese GitHub calcola i dati nuovi e li salva
in `dati/`; l'app si aggiorna da sola. Puoi avviarlo anche a mano dalla scheda *Actions*.

## Aggiungere una storia

In `moduli.py`, nell'elenco `STORIE`, aggiungi una voce con titolo, indicatore, anno, periodo e testo.

## Aggiungere un indicatore

In `moduli.py` copia un indicatore simile, cambia dataset, banda, unità, colori e spiegazione,
e aggiungi il suo nome all'elenco `indicatori` della sezione. Per una nuova sezione aggiungi una voce a `MODULI`.

## Limiti dei dati

- Le risoluzioni vanno da 10 metri (Sentinel-2) a circa 11 km (ERA5-Land): le mappe mostrano regioni,
  province e grandi luoghi, non singoli edifici.
- Con nuvole o neve i satelliti ottici non misurano: alcuni periodi possono mancare.
- L'ozono è la colonna totale, quasi tutta stratosferica: non è l'ozono che respiriamo.
- Earth Engine è gratuito per uso non commerciale. Per un uso commerciale serve una licenza.

Dati: Copernicus (Unione europea / ESA / ECMWF), NASA, NOAA, Università del Maryland, Google.
