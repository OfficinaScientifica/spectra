"""
Precalcola i dati reali di SPECTRA e li salva nella cartella dati/.

Così l'app online legge file già pronti: è veloce anche con molti visitatori
e non consuma le quote gratuite di Earth Engine a ogni visita.

Esempi (dal terminale, nella cartella del progetto):

    python prepara_dati.py --verifica              # prova ogni dataset su un solo mese
    python prepara_dati.py                         # calcola tutto ciò che manca (lungo!)
    python prepara_dati.py --indicatori aria_no2   # solo un indicatore
    python prepara_dati.py --ultimi-mesi 3         # ricalcola solo gli ultimi 3 mesi

Accesso a Earth Engine:
- sul tuo computer: esegui prima una volta  earthengine authenticate  e passa --progetto NOME
- in automatico (GitHub Actions): variabili GEE_PROJECT e GEE_SERVICE_ACCOUNT_JSON
"""

import argparse
import os
import sys
import time

import pandas as pd

import motore as m
from moduli import INDICATORI, MODULI


def luoghi_di(ind_id: str) -> dict:
    luoghi = {}
    for mod in MODULI:
        if ind_id in mod["indicatori"]:
            luoghi.update(mod["luoghi"])
    return luoghi


def periodi(ind_id: str, ultimi_mesi: int | None) -> list[pd.Timestamp]:
    ind = INDICATORI[ind_id]
    a0, _ = m.anni(ind_id)
    fine = m.ultimo_completo(ind_id)  # il mese in corso si salva solo quando è finito
    freq = "YS" if ind["base"] == "year" else "MS"
    # dal più recente al più vecchio: i dati che si guardano di più arrivano per primi
    tutti = list(pd.date_range(f"{a0}-01-01", fine, freq=freq))[::-1]
    if ultimi_mesi:
        limite = pd.Timestamp.today().normalize() - pd.DateOffset(months=ultimi_mesi + ind.get("ritardo", 1))
        tutti = [t for t in tutti if t >= limite]
    return tutti


AVVIO = time.time()


def tempo_scaduto(minuti: float | None) -> bool:
    return bool(minuti) and (time.time() - AVVIO) / 60 > minuti


def calcola(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], ricalcola: bool, minuti: float | None = None) -> None:
    ind = INDICATORI[ind_id]
    esistenti = m.leggi_precalcolati(ind_id, bersaglio)
    if esistenti is not None and not ricalcola:
        inizi = [t for t in inizi if t not in set(esistenti["inizio"])]
    if not inizi:
        print(f"  {bersaglio}: già completo")
        return
    aree = m.bersagli(bersaglio, luoghi_di(ind_id))
    unita = "year" if ind["base"] == "year" else "month"
    # a blocchi di 12 periodi, salvando ogni volta: se si interrompe, non si perde il lavoro fatto
    for i in range(0, len(inizi), 12):
        if tempo_scaduto(minuti):
            return
        blocco = inizi[i:i + 12]
        t0 = time.time()
        nuovi = m.calcola_gee(ind_id, aree, [t.strftime("%Y-%m-%d") for t in blocco], unita, 1)
        m.scrivi_precalcolati(ind_id, bersaglio, nuovi)
        print(f"  {bersaglio}: {min(blocco):%Y-%m} → {max(blocco):%Y-%m}  {len(nuovi)} valori  ({time.time() - t0:.0f} s)")


def verifica() -> int:
    errori = 0
    for r in m.verifica_indicatori():
        print(f"{r['esito']} {r['id']:18s} {r['dettaglio']}")
        errori += r["esito"] != "✅"
    return errori


def main() -> None:
    p = argparse.ArgumentParser(description="Precalcola i dati reali di SPECTRA")
    p.add_argument("--progetto", default=os.environ.get("GEE_PROJECT", ""), help="progetto Google Cloud")
    p.add_argument("--indicatori", nargs="*", default=list(INDICATORI), help="quali indicatori (predefinito: tutti)")
    p.add_argument("--modulo", default=None, help="solo gli indicatori di una sezione (es. aria, acqua, mare…)")
    p.add_argument("--ultimi-mesi", type=int, default=None, help="ricalcola solo gli ultimi N mesi")
    p.add_argument("--ricalcola", action="store_true", help="ricalcola anche i periodi già presenti")
    p.add_argument("--verifica", action="store_true", help="prova ogni dataset su un solo mese e basta")
    p.add_argument("--minuti", type=float, default=None,
                   help="si ferma dopo questi minuti (i dati salvati restano: il prossimo avvio riprende da lì)")
    a = p.parse_args()

    errore = m.inizializza_earth_engine(a.progetto, os.environ.get("GEE_SERVICE_ACCOUNT_JSON") or None)
    if errore:
        sys.exit(f"Earth Engine non disponibile: {errore}")

    if a.verifica:
        sys.exit(1 if verifica() else 0)

    if a.modulo:
        a.indicatori = next(mod["indicatori"] for mod in MODULI if mod["id"] == a.modulo)
    for ind_id in a.indicatori:
        ind = INDICATORI[ind_id]
        inizi = periodi(ind_id, a.ultimi_mesi)
        print(f"\n{ind_id} – {ind['nome']} ({len(inizi)} periodi)")
        for bersaglio in [*ind["livelli"], "luoghi"]:
            if tempo_scaduto(a.minuti):
                print("\nTempo a disposizione finito: il prossimo avvio riprende da qui.")
                return
            try:
                calcola(ind_id, bersaglio, inizi, a.ricalcola or bool(a.ultimi_mesi), a.minuti)
            except Exception as e:  # noqa: BLE001
                print(f"  {bersaglio}: ERRORE {str(e)[:300]}")


if __name__ == "__main__":
    main()
