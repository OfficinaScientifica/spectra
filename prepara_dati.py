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


def periodi(ind: dict, ultimi_mesi: int | None) -> list[pd.Timestamp]:
    a0, a1 = ind["anni"]
    oggi = pd.Timestamp.today().normalize()
    fine = min(pd.Timestamp(a1, 12, 1), oggi.replace(day=1) - pd.offsets.MonthBegin(1))
    if ind["base"] == "year":
        tutti = list(pd.date_range(f"{a0}-01-01", f"{min(a1, oggi.year - 1)}-01-01", freq="YS"))
    else:
        tutti = list(pd.date_range(f"{a0}-01-01", fine, freq="MS"))
    if ultimi_mesi:
        limite = oggi - pd.DateOffset(months=ultimi_mesi + 1)
        tutti = [t for t in tutti if t >= limite]
    return tutti


def calcola(ind_id: str, bersaglio: str, inizi: list[pd.Timestamp], ricalcola: bool) -> None:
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
        blocco = inizi[i:i + 12]
        t0 = time.time()
        nuovi = m.calcola_gee(ind_id, aree, [t.strftime("%Y-%m-%d") for t in blocco], unita, 1)
        m.scrivi_precalcolati(ind_id, bersaglio, nuovi)
        print(f"  {bersaglio}: {blocco[0]:%Y-%m} → {blocco[-1]:%Y-%m}  {len(nuovi)} valori  ({time.time() - t0:.0f} s)")


def verifica() -> int:
    """Prova ogni indicatore su un solo periodo e su tutte le regioni: serve a scoprire subito
    se un dataset ha cambiato nome o se manca un permesso."""
    errori = 0
    aree = m.bersagli("Regioni")
    for ind_id, ind in INDICATORI.items():
        anno = min(ind["anni"][1], 2024)
        try:
            d = m.calcola_gee(ind_id, aree, [f"{anno}-07-01" if ind["base"] == "month" else f"{anno}-01-01"],
                              "year" if ind["base"] == "year" else "month", 1)
            if d.empty:
                print(f"⚠️  {ind_id:18s} nessun valore (dataset vuoto in quel periodo?)")
                errori += 1
            else:
                print(f"✅ {ind_id:18s} {len(d):2d} regioni  min {d['valore'].min():10.3f}  "
                      f"max {d['valore'].max():10.3f}  {ind['unita']}")
        except Exception as e:  # noqa: BLE001
            print(f"❌ {ind_id:18s} {str(e)[:200]}")
            errori += 1
    return errori


def main() -> None:
    p = argparse.ArgumentParser(description="Precalcola i dati reali di SPECTRA")
    p.add_argument("--progetto", default=os.environ.get("GEE_PROJECT", ""), help="progetto Google Cloud")
    p.add_argument("--indicatori", nargs="*", default=list(INDICATORI), help="quali indicatori (predefinito: tutti)")
    p.add_argument("--ultimi-mesi", type=int, default=None, help="ricalcola solo gli ultimi N mesi")
    p.add_argument("--ricalcola", action="store_true", help="ricalcola anche i periodi già presenti")
    p.add_argument("--verifica", action="store_true", help="prova ogni dataset su un solo mese e basta")
    a = p.parse_args()

    errore = m.inizializza_earth_engine(a.progetto, os.environ.get("GEE_SERVICE_ACCOUNT_JSON") or None)
    if errore:
        sys.exit(f"Earth Engine non disponibile: {errore}")

    if a.verifica:
        sys.exit(1 if verifica() else 0)

    for ind_id in a.indicatori:
        ind = INDICATORI[ind_id]
        inizi = periodi(ind, a.ultimi_mesi)
        print(f"\n{ind_id} – {ind['nome']} ({len(inizi)} periodi)")
        for bersaglio in ("Regioni", "Province", "luoghi"):
            try:
                calcola(ind_id, bersaglio, inizi, a.ricalcola or bool(a.ultimi_mesi))
            except Exception as e:  # noqa: BLE001
                print(f"  {bersaglio}: ERRORE {str(e)[:300]}")


if __name__ == "__main__":
    main()
