"""
Versione inglese di SPECTRA.

- UI: frasi dell'interfaccia (italiano -> inglese)
- MODULI_EN, INDICATORI_EN, STORIE_EN: testi dei contenuti
Per aggiungere una lingua basta copiare questi dizionari.
"""

UI = {
    # navigazione e home
    "Home": "Home", "Esplora": "Explore", "Riservato": "Restricted", "Area tecnica": "Technical area",
    "Il tuo comune": "Your municipality", "Per la scuola": "For schools",
    "L'Italia vista dai satelliti. Aria, acqua, mare, fuoco, calore, neve e città: regione per regione, comune per comune, "
    "mese per mese. Dati aperti di Copernicus (Unione europea ed ESA), NASA e NOAA.":
        "Italy seen from satellites. Air, water, sea, fire, heat, snow and cities: region by region, municipality by "
        "municipality, month by month. Open data from Copernicus (European Union and ESA), NASA and NOAA.",
    "un progetto Officina Scientifica": "an Officina Scientifica project",
    "Temi": "Themes", "Indicatori": "Indicators", "Luoghi": "Places", "Dati": "Data",
    "aria, acqua, mare, fuoco, calore, neve, città": "air, water, sea, fire, heat, snow, cities",
    "dai gas in atmosfera alle luci notturne": "from atmospheric gases to night lights",
    "comuni italiani da cercare": "Italian municipalities to search", "dal 2017": "since 2017",
    "fino all'ultimo mese pubblicato": "up to the latest published month",
    "Come funziona": "How it works", "Apri": "Open",
    "1 · Scegli un tema": "1 · Pick a theme", "2 · Muovi il tempo": "2 · Move through time",
    "3 · Cerca il tuo comune": "3 · Find your municipality",
    "Mappa dell'Italia a livelli di colore, per regioni o province": "Colour-coded map of Italy, by region or province",
    "Animazione giorno per giorno, mese per mese o anno per anno": "Day-by-day, month-by-month or year-by-year animation",
    "La carta d'identità ambientale di ogni comune, da condividere": "The environmental ID card of every municipality, ready to share",
    "Dati: Copernicus (UE/ESA/ECMWF), NASA, NOAA, Google Earth Engine. Confini: ISTAT tramite openpolis (CC BY). "
    "Un progetto Officina Scientifica.":
        "Data: Copernicus (EU/ESA/ECMWF), NASA, NOAA, Google Earth Engine. Boundaries: ISTAT via openpolis (CC BY). "
        "An Officina Scientifica project.",
    "Lingua": "Language",
    # pagina di sezione
    "indicatori": "indicators", "regioni · province · comuni": "regions · provinces · municipalities",
    "dati satellitari aperti": "open satellite data", "⚠️ dati dimostrativi": "⚠️ demo data",
    "Che cosa vuoi vedere": "What do you want to see",
    "📖 Storie da esplorare · un clic e la mappa va al punto giusto":
        "📖 Stories to explore · one click and the map jumps to the right place",
    "Media delle aree": "Average of areas", "Rispetto al normale": "Compared with normal",
    "Valore più alto": "Highest value", "Valore più basso": "Lowest value",
    "media 2019–2023 dello stesso mese": "2019–2023 average of the same month",
    "nessun dato del periodo di riferimento": "no data for the reference period",
    "🗺️ Mappa": "🗺️ Map", "🎞️ Animazione": "🎞️ Animation", "📍 Città e luoghi": "📍 Cities and places",
    "🔬 La scienza": "🔬 The science", "📤 Condividi": "📤 Share",
    "Suddivisione": "Areas", "Anno": "Year", "Periodo": "Period", "🎨 Colori": "🎨 Colours",
    "Come dividere i colori": "How to split the colours", "Quantili": "Quantiles", "Intervalli uguali": "Equal intervals",
    "Numero di livelli di colore": "Number of colour levels", "Mostra": "Show", "Valori": "Values",
    "Differenza dal normale": "Difference from normal",
    "I 10 valori più alti": "Top 10 values", "I più sopra il normale": "Furthest above normal",
    "⬇️ Scarica i dati (CSV)": "⬇️ Download data (CSV)",
    "Passa il mouse su un'area per leggere il valore; le aree senza colore non hanno dati.":
        "Hover over an area to read its value; areas without colour have no data.",
    "Fonte": "Source", "somma dei mesi": "sum of months",
    "⏳ Periodo non ancora completo: i dati arrivano fino a": "⏳ Period not yet complete: data available up to",
    "mese in corso compreso": "current month included",
    "Nessun dato per questa scelta: prova un altro periodo.": "No data for this choice: try another period.",
    "Errore nel calcolo": "Calculation error", "Calcolo in corso…": "Calculating…",
    "Normale = media dello stesso periodo negli anni": "Normal = average of the same period in the years",
    "Guarda come cambiano i colori nel tempo. Premi ▶ Avvia o trascina il cursore: il periodo in alto e il punto sul "
    "grafico mostrano dove sei. La scala dei colori resta la stessa.":
        "Watch the colours change over time. Press ▶ Play or drag the slider: the period at the top and the dot on the "
        "chart show where you are. The colour scale stays the same.",
    "Passo": "Step", "Anni da animare": "Years to animate", "Dal … al …": "From … to …",
    "Scegli la data di inizio e quella di fine.": "Pick a start date and an end date.",
    "Un singolo giorno ha molti buchi: con nuvole o neve il satellite non misura.":
        "A single day has many gaps: the satellite cannot measure through clouds or snow.",
    "▶ Prepara l'animazione": "▶ Prepare the animation",
    "Nessun dato per l'animazione in questo periodo.": "No data for the animation in this period.",
    "Cerca un comune o scegli un luogo ★": "Search a municipality or pick a place ★",
    "Scrivi il nome di un comune…": "Type the name of a municipality…",
    "Grafico": "Chart", "📈 Linea del tempo": "📈 Timeline", "🗓️ Anni sovrapposti": "🗓️ Years overlaid",
    "Luogo da confrontare": "Place to compare", "Aggiungi il normale": "Add the normal", "Normale": "Normal",
    "Media 2019–2023 di ogni mese: richiede qualche secondo in più.": "2019–2023 average for each month: takes a few more seconds.",
    "Ogni linea è un anno: l'anno più recente è quello più spesso e luminoso. Passa il dito o il mouse su un mese per confrontare i valori.":
        "Each line is a year: the most recent one is the thickest and brightest. Tap or hover over a month to compare values.",
    "Raggio per i comuni (km)": "Radius for municipalities (km)", "Anni": "Years",
    "Scrivi il nome di un comune o scegli un luogo per vedere come cambia nel tempo.":
        "Type a municipality or pick a place to see how it changes over time.",
    "Nessun dato disponibile per questa scelta.": "No data available for this choice.",
    "Media": "Average", "Il più alto": "Highest", "Il più basso": "Lowest",
    "Ogni valore è la media su un cerchio intorno al luogo.": "Each value is the average over a circle around the place.",
    "Tabella dei dati": "Data table", "⬇️ Scarica CSV": "⬇️ Download CSV",
    "Come leggere la mappa.": "How to read the map.",
    "Ogni colore è una fascia di valori. Con i quantili ogni colore ha lo stesso numero di aree, utile per dire chi sta "
    "sopra e chi sotto; con gli intervalli uguali ogni colore copre la stessa ampiezza di valori, utile per vedere quanto "
    "sono grandi le differenze. Nella vista «differenza dal normale» il blu (o il marrone) indica valori sotto la media "
    "2019–2023 e il rosso (o il verde) valori sopra.":
        "Each colour is a range of values. With quantiles each colour has the same number of areas, useful to tell who "
        "is above and who is below; with equal intervals each colour covers the same range of values, useful to see how "
        "big the differences are. In the 'difference from normal' view, blue (or brown) means below the 2019–2023 "
        "average and red (or green) means above.",
    "Unità": "Unit", "Dati dal": "Data from", "a": "to",
    "Scarica questa mappa come immagine o animazione, con titolo, legenda e fonte, pronta per i social.":
        "Download this map as an image or animation, with title, legend and source, ready for social media.",
    "Formato": "Format", "🖼️ Crea l'immagine": "🖼️ Create the image", "🎞️ Crea la GIF animata": "🎞️ Create the animated GIF",
    "⬇️ Scarica l'immagine (PNG)": "⬇️ Download the image (PNG)", "⬇️ Scarica la GIF": "⬇️ Download the GIF",
    "La GIF usa il passo e il periodo scelti nella scheda Animazione.":
        "The GIF uses the step and period chosen in the Animation tab.",
    "Prima apri la mappa per scegliere che cosa mostrare.": "Open the map first to choose what to show.",
    "Mostro i dati già precalcolati.": "Showing pre-computed data.",
    "Mostro solo i periodi già precalcolati: ne mancano": "Showing only pre-computed periods: missing",
    "su": "of", "Calcolo sui server di Earth Engine…": "Computing on Earth Engine servers…",
    "rispetto a": "compared with", "sul normale": "vs normal",
    # comune
    "Carta d'identità ambientale": "Environmental ID card",
    "Cerca il tuo comune": "Find your municipality", "Tema": "Theme", "Panoramica": "Overview",
    "Raggio intorno al comune (km)": "Radius around the municipality (km)",
    "Ultimo dato": "Latest data", "Italia": "Italy", "Ultimi 24 mesi": "Last 24 months",
    "🔗 Link da condividere": "🔗 Link to share", "⬇️ Scarica la carta (immagine)": "⬇️ Download the card (image)",
    "Ogni valore è la media su un cerchio intorno al comune; «Italia» è la media delle regioni.":
        "Each value is the average over a circle around the municipality; 'Italy' is the average of the regions.",
    "La prima volta i dati reali di un comune richiedono uno o due minuti, poi restano in memoria.":
        "The first time, real data for a municipality take a minute or two; then they stay in memory.",
    "Scegli un comune per vedere la sua carta d'identità ambientale.":
        "Pick a municipality to see its environmental ID card.",
    "cerchio di": "circle of", "ultimi dati disponibili": "latest available data",
    # scuola
    "Schede pronte per la classe: ogni storia diventa una lezione di scienze, geografia o educazione civica, con domande "
    "guida e attività da fare con la mappa.":
        "Ready-made lesson sheets: each story becomes a science, geography or civics lesson, with guiding questions "
        "and activities to do with the map.",
    "Età": "Age", "Durata": "Duration", "Materie": "Subjects", "Obiettivi": "Goals", "Domande guida": "Guiding questions",
    "Attività": "Activities", "🗺️ Apri la mappa": "🗺️ Open the map", "⬇️ Scarica la scheda (da stampare)": "⬇️ Download the sheet (printable)",
    "Le schede sono in italiano.": "Lesson sheets are in Italian.",
}

MESI = {"it": ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"],
        "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]}
STAGIONI_EN = {"Tutto l'anno": "Whole year", "Inverno (dic–feb)": "Winter (Dec–Feb)", "Primavera (mar–mag)": "Spring (Mar–May)",
               "Estate (giu–ago)": "Summer (Jun–Aug)", "Autunno (set–nov)": "Autumn (Sep–Nov)",
               "inverno": "winter", "primavera": "spring", "estate": "summer", "autunno": "autumn"}
PASSI_EN = {"Giorno per giorno": "Day by day", "Settimana per settimana": "Week by week", "Mese per mese": "Month by month",
            "Stagione per stagione": "Season by season", "Anno per anno": "Year by year"}
LIVELLI_EN = {"Regioni": "Regions", "Province": "Provinces", "Mari": "Seas"}
UNITA_EN = {"% dell'area": "% of area", "% del volume": "% by volume", "% del territorio": "% of land",
            "indice da −1 a 1": "index from −1 to 1", "unità Dobson (DU)": "Dobson units (DU)", "indice": "index"}

MODULI_EN = {
    "aria": dict(nome="Air", titolo="The chemistry of the air",
                 descrizione="Nitrogen dioxide, fine particles, methane, ozone and other gases measured from space."),
    "acqua": dict(nome="Water", titolo="Lakes, rivers and drought",
                  descrizione="Surface water, rainfall, soil moisture and algae in lakes: where water is missing and where it abounds."),
    "mare": dict(nome="Sea", titolo="The warming Mediterranean", descrizione="The temperature of Italian seas, month by month."),
    "fuoco": dict(nome="Fire and forests", titolo="Wildfires and woodland",
                  descrizione="Burned areas, vegetation health and lost forests."),
    "calore": dict(nome="Heat", titolo="Heat seen from space",
                   descrizione="Land and air temperatures, urban heat islands and heatwaves."),
    "neve": dict(nome="Snow", titolo="Snow and water reserves",
                 descrizione="How much snow covers the mountains and how much water it holds."),
    "luci": dict(nome="Cities and land", titolo="Built-up and illuminated Italy",
                 descrizione="Night lights and land covered by buildings and roads, seen from space."),
}

INDICATORI_EN = {
    "aria_no2": dict(nome="NO₂ – nitrogen dioxide", spiegazione="""
**What it measures.** The amount of NO₂ in the troposphere (the lowest 10–15 km of the atmosphere), summed vertically above each point.

**Where it comes from.** High-temperature combustion: traffic, heating, industry, power plants. In a flame, nitrogen and oxygen
from the air form NO, which reacts with ozone to become NO₂ (NO + O₃ → NO₂ + O₂).

**Why it rises in winter.** The air layer near the ground is shallower and mixes less, heating is switched on, and with less
sunlight NO₂ breaks down more slowly (NO₂ + light → NO + O). It lives only a few hours, so the map shows where it is emitted.
"""),
    "aria_ch4": dict(nome="CH₄ – methane", spiegazione="""
**What it measures.** The average fraction of methane in the dry air column, in parts per billion (ppb).

**Where it comes from.** Livestock, rice fields, landfills, leaks from gas extraction and distribution.

**Why it varies little.** Methane lives about a decade, so it is well mixed: differences between places are small. The rise over
the years is the clearest signal. Clouds and snow block the measurement, so methane data have many gaps.
"""),
    "aria_o3": dict(nome="O₃ – ozone (total column)", spiegazione="""
**What it measures.** All the ozone in the air column, in Dobson units. About 90% is in the stratosphere, the layer that protects
us from ultraviolet light. It peaks in spring, when ozone is transported from the tropics.

**Careful.** This is not the ozone we breathe: ground-level ozone is a secondary pollutant made by sunlight from nitrogen oxides
and volatile organic compounds.
"""),
    "aria_so2": dict(nome="SO₂ – sulphur dioxide", spiegazione="""
**What it measures.** The amount of SO₂ in the air column.

**Where it comes from.** Sulphur-containing fuels (coal, heavy oil, refineries, ships) and volcanoes: in Italy the strongest signal
is Etna. Far from volcanoes the data are very noisy and averages can even be negative: a limit of the instrument.
"""),
    "aria_co": dict(nome="CO – carbon monoxide", spiegazione="""
**What it measures.** The amount of CO in the air column.

**Where it comes from.** Incomplete combustion: wildfires, wood stoves, traffic. It lives one or two months, so it travels far:
a large fire raises values over entire regions.
"""),
    "aria_hcho": dict(nome="HCHO – formaldehyde", spiegazione="""
**What it measures.** The amount of formaldehyde in the troposphere.

**Where it comes from.** Almost all of it forms in the air from the oxidation of volatile organic compounds. In summer the main source
is isoprene released by plants in the heat, which is why it rises in summer. Fires produce a lot of it too.
"""),
    "aria_pm25": dict(nome="PM2.5 – fine particles", spiegazione="""
**What it measures.** The concentration of airborne particles smaller than 2.5 thousandths of a millimetre, in micrograms per
cubic metre, near the ground. They are the most harmful to health because they reach deep into the lungs.

**Where they come from.** Heating (especially wood), traffic, industry, farming and livestock: ammonia from fields reacts in the air
with nitrogen oxides and forms "secondary" particles.

**Where the data come from.** The Copernicus Atmosphere Monitoring Service (CAMS), which combines satellite measurements and a
chemical model. The resolution is about 40 km: it shows large areas, not single streets.
"""),
    "acqua_superficie": dict(nome="Surface water", spiegazione="""
**What it measures.** The percentage of land covered by water (lakes, rivers, lagoons, flooded rice fields), computed from 10 m
Sentinel-2 images classified automatically by an artificial intelligence model (Dynamic World).

**How to read it.** Regions with large lakes have higher values. Over time, a drop signals drought or shrinking lakes; a rise,
floods or rice fields flooded in spring. Look for summer 2022, when the Po and many northern lakes hit record lows.
"""),
    "acqua_pioggia": dict(nome="Precipitation", spiegazione="""
**What it measures.** Rain (and snow, as water) fallen in the period, in millimetres. 1 mm means 1 litre of water per square metre.

**Where the data come from.** A "reanalysis": a weather model that combines billions of observations from satellites, stations and
balloons to reconstruct the weather of every past day. Look for the 2022 drought in the north and the Emilia-Romagna floods of
May 2023. For a whole year, months are added up.
"""),
    "acqua_suolo": dict(nome="Soil moisture", spiegazione="""
**What it measures.** How much water is in the top 7 cm of soil, as a percentage of volume.

**Why it matters.** It is the reservoir plants drink from: below certain thresholds crops suffer and woods burn more easily.
It drops everywhere in summer, much more in the south.
"""),
    "acqua_laghi_ndci": dict(nome="Chlorophyll in lakes (NDCI, experimental)", spiegazione="""
**What it measures.** An index of how much chlorophyll, i.e. how many algae, is in the water of lakes and lagoons. It compares red
light, absorbed by chlorophyll, with "red edge" light at 705 nm, reflected by algae.

**How to read it.** Higher values mean more algae: in summer, with heat and nutrients from farming, some lakes "bloom" and the water
turns green. It is a relative index, not a concentration in mg/m³.

**Experimental.** It works only where enough water is visible, so provinces without lakes stay empty.
"""),
    "mare_temperatura": dict(nome="Sea surface temperature", spiegazione="""
**What it measures.** The temperature of the top few centimetres of sea water, combining infrared satellites, ships and buoys.

**Why it matters.** The Mediterranean is warming faster than the global ocean average. Marine heatwaves stress seagrass meadows,
fish and corals, and a warmer sea feeds heavier autumn rainfall. Look for summers 2023 and 2024.
"""),
    "fuoco_bruciato": dict(nome="Burned area", spiegazione="""
**What it measures.** The percentage of land where the satellite saw vegetation burn. For a whole year, months are added up.

**How the satellite sees it.** It compares images before and after: a burned area suddenly turns dark and stops reflecting infrared
light the way living plants do. Look for summer 2021 (Montiferru in Sardinia, Sicily, Aspromonte) and 2017.
"""),
    "foreste_ndvi": dict(nome="Vegetation vigour (NDVI)", spiegazione="""
**What it measures.** How green and active vegetation is. Healthy leaves absorb red light for photosynthesis and strongly reflect
near-infrared light: NDVI compares the two. NDVI = (infrared − red) / (infrared + red).

**How to read it.** Below 0.2: bare soil, cities, rock. Above 0.6: lush forests and crops. It rises in spring and falls with summer
drought and after fires.
"""),
    "foreste_perdita": dict(nome="Forest lost in the year", spiegazione="""
**What it measures.** The percentage of area where tree cover disappeared that year: logging, fires, windthrow, pests.
The data exist only once a year.

**Look for.** Storm Vaia at the end of October 2018, which felled millions of trees across Veneto, Trentino and Friuli.
"""),
    "calore_giorno": dict(nome="Land surface temperature by day", spiegazione="""
**What it measures.** The temperature of the surface (asphalt, roofs, fields, forests) seen by the satellite around 10:30 am, in °C.
It is not the air temperature: in summer asphalt can exceed 50 °C.

**How it is measured.** Every body emits thermal infrared radiation, more the hotter it is: the satellite measures it and converts it
into temperature. Look for urban heat islands and the July 2023 heatwave.
"""),
    "calore_notte": dict(nome="Land surface temperature at night", spiegazione="""
**What it measures.** The surface temperature around 10:30 pm.

**Why it is interesting.** At night the urban heat island stands out: concrete and asphalt slowly release the heat stored during the
day, while countryside and forests cool quickly. Hot nights weigh most on health during heatwaves.
"""),
    "calore_aria": dict(nome="Air temperature at 2 metres", spiegazione="""
**What it measures.** The average air temperature 2 metres above the ground, the one in weather reports.

**Where the data come from.** The ERA5-Land reanalysis of the Copernicus Climate Change Service, which reconstructs past climate by
combining a model with observations. Comparing years shows ongoing warming.
"""),
    "neve_copertura": dict(nome="Snow cover", spiegazione="""
**What it measures.** On average, how much of the land is covered by snow in the period, as a percentage.

**How the satellite recognises it.** Snow is very bright in visible light but absorbs short-wave infrared, unlike clouds: comparing
the two bands (NDSI index) separates snow from clouds. Look for winter 2021-2022, with very little snow on the Alps.
"""),
    "neve_acqua": dict(nome="Snow on the ground (water equivalent)", spiegazione="""
**What it measures.** How much water you would get by melting all the snow on the ground, in millimetres.

**Why it matters.** Snow is a water reserve: it builds up in winter and melts in spring and summer, feeding rivers, lakes and
hydropower plants. Little snow today means lower rivers in a few months.
"""),
    "luci_notte": dict(nome="Night-time brightness", spiegazione="""
**What it measures.** How much artificial light rises into space at night, measured by a sensor so sensitive it can see a single lit
ship on the open sea.

**How to read it.** It draws where we live and work: cities, motorways, ports, industrial areas. Over time it shows urban sprawl,
the switch to LEDs and the light pollution that erases the stars.
"""),
    "territorio_costruito": dict(nome="Built-up surface", spiegazione="""
**What it measures.** The percentage of land occupied by buildings, roads and other built surfaces, recognised automatically in
Sentinel-2 images by an artificial intelligence model.

**Why it matters.** Land covered by concrete no longer absorbs rain, grows food or hosts life: this is "land take". It grows a little
every year and almost never goes back. Official Italian figures are in ISPRA's annual report.
"""),
}

STORIE_EN = {
    "Il lockdown del 2020": dict(titolo="The 2020 lockdown",
                                 testo="In spring 2020 traffic collapsed: compare the Po Valley with the same season in 2019."),
    "L'inverno in Pianura Padana": dict(titolo="Winter in the Po Valley",
                                        testo="In winter, still air and heating trap NO₂ in the Po Valley."),
    "Lo zolfo dell'Etna": dict(titolo="Etna's sulphur",
                               testo="In 2021 Etna produced dozens of lava fountains: volcanic SO₂ dominates Sicily."),
    "Le polveri dell'inverno": dict(titolo="Winter dust",
                                    testo="Wood stoves, traffic and still air: in winter fine particles build up in the Po Valley."),
    "La grande siccità del 2022": dict(titolo="The great 2022 drought",
                                       testo="2022 was one of the driest years on record in the north: the Po hit historic lows."),
    "L'alluvione in Emilia-Romagna": dict(titolo="The Emilia-Romagna floods",
                                          testo="In May 2023 exceptional rain made dozens of rivers overflow in Romagna."),
    "Il suolo assetato": dict(titolo="Thirsty soil",
                              testo="Soil moisture in summer 2022: the reservoir plants drink from was almost empty."),
    "Il Mediterraneo che scotta": dict(titolo="The scorching Mediterranean",
                                       testo="In summer 2024 many Italian seas went above 28 °C for weeks: a marine heatwave."),
    "L'estate di fuoco 2021": dict(titolo="The 2021 summer of fire",
                                   testo="Montiferru in Sardinia, Sicily, Aspromonte: one of the worst fire seasons in recent years."),
    "La tempesta Vaia": dict(titolo="Storm Vaia",
                             testo="At the end of October 2018 winds of up to 200 km/h felled millions of trees in Veneto, Trentino and Friuli."),
    "Luglio 2023": dict(titolo="July 2023", testo="The July 2023 heatwave broke records across half of Italy."),
    "Le notti calde delle città": dict(titolo="Hot city nights",
                                       testo="At night asphalt and concrete release heat: the urban heat island stands out."),
    "L'inverno senza neve": dict(titolo="The winter without snow",
                                 testo="Winter 2021-2022 was very poor in snow on the Alps: the 2022 drought started here."),
    "L'Italia di notte": dict(titolo="Italy at night",
                              testo="Cities, motorways and ports draw the map of where we live and work."),
    "Il cemento che avanza": dict(titolo="Advancing concrete",
                                  testo="The built-up share grows a little each year, especially around cities and along the coasts."),
}
