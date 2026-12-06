# SPECTRA

**S**atellite **P**latform for **E**nvironmental **C**hemistry, **T**racking and **R**egional **A**nalysis — un progetto Officina Scientifica.

Web app che mostra i gas in atmosfera sopra l'Italia misurati dal satellite Copernicus Sentinel-5P:
NO₂, metano, ozono, SO₂, CO e formaldeide. Ha due schede:

- **Mappa dell'Italia**: regioni o province colorate a livelli secondo la media del gas
  nell'anno o nella stagione scelta, con classifica delle aree più alte e più basse.
  Sotto, la sezione **Evoluzione nel tempo**: una mappa animata con cursore temporale e pulsante
  ▶ Avvia, giorno per giorno (fino a 3 mesi), settimana per settimana (fino a 2 anni), mese per mese
  o stagione per stagione. La data in alto e il punto rosso sul grafico della media mostrano il periodo.
  Con i dati reali il calcolo può richiedere qualche minuto, poi resta in memoria per 24 ore.
- **Andamento nel tempo**: grafico mese per mese e confronto tra città.

I confini di regioni e province sono nella cartella `confini` (dati ISTAT, tramite
openpolis/geojson-italy, licenza CC BY): non spostarla.

## 1. Provarla sul tuo computer (modalità dimostrativa)

1. Installa Python 3.11 o più recente da https://www.python.org/downloads/
   Su Windows spunta la casella **"Add Python to PATH"** durante l'installazione.
2. Estrai questa cartella dove vuoi, per esempio sul Desktop.
3. Apri un terminale dentro la cartella:
   - Windows: apri la cartella, scrivi `cmd` nella barra dell'indirizzo e premi Invio.
   - Mac: tasto destro sulla cartella → "Nuovo terminale nella cartella".
4. Installa le librerie (solo la prima volta):

   ```
   pip install -r requirements.txt
   ```

5. Avvia l'app:

   ```
   streamlit run app.py
   ```

   Si apre il browser su http://localhost:8501. Per chiudere, premi Ctrl+C nel terminale.

In modalità dimostrativa i numeri sono **inventati**: servono solo a vedere l'interfaccia.

## 2. Collegarla ai dati reali (Google Earth Engine)

1. Registrati gratis per uso non commerciale: https://code.earthengine.google.com/register
   Crea un progetto Google Cloud e annota il suo nome (per esempio `atmosfera-123456`).
2. Nel terminale, dentro la cartella, esegui una volta:

   ```
   earthengine authenticate
   ```

   Si apre il browser: accedi con lo stesso account Google.
3. Avvia l'app, scegli **Earth Engine (dati reali)** nella barra a sinistra e scrivi il nome del progetto.

Il primo calcolo richiede da qualche secondo a un minuto per città. I risultati poi restano in memoria per 24 ore.

## 3. Personalizzarla

Le spiegazioni chimiche sono nel file `app.py`, nel dizionario `GAS`, alla voce `"spiegazione"`.
Riscrivile con la tua voce di divulgatore: è la parte che rende l'app tua.
Le città sono nel dizionario `CITTA` (nome, latitudine, longitudine).

## 4. Pubblicarla online (passo successivo)

La strada prevista è Streamlit Community Cloud (gratuito), con il codice su GitHub.
Per i dati reali online serve un "account di servizio" di Google Cloud, registrato su Earth Engine,
la cui chiave si salva nei *secrets* dell'app con questo formato:

```toml
gee_project = "nome-del-progetto"

[gee_service_account]
type = "service_account"
project_id = "nome-del-progetto"
private_key_id = "..."
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
client_email = "nome@nome-del-progetto.iam.gserviceaccount.com"
client_id = "..."
token_uri = "https://oauth2.googleapis.com/token"
```

Non mettere mai questa chiave nel codice o su GitHub.

## Limiti dei dati

- La risoluzione è di qualche chilometro: si vedono città e regioni, non singoli impianti.
- Con nuvole o neve il satellite non misura, quindi alcuni mesi possono mancare. Succede soprattutto con il metano.
- L'ozono è la colonna totale, quasi tutta stratosferica: non è l'ozono che respiriamo.
- Earth Engine è gratuito solo per uso non commerciale. Per un uso commerciale serve una licenza
  oppure il Copernicus Data Space Ecosystem.

Dati: Copernicus Sentinel-5P (ESA / Commissione europea), prodotti L3 OFFL in Google Earth Engine.
