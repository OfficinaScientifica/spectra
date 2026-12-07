"""
Immagini e animazioni per i social, con il marchio SPECTRA · Officina Scientifica.
Usa solo matplotlib e Pillow: nessun browser e nessun servizio esterno.
"""

from __future__ import annotations

import io
import math

import matplotlib

matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.collections import PatchCollection  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402


def _figura(larghezza, altezza):
    """Figura indipendente da pyplot: sicura anche con più utenti che esportano insieme."""
    fig = Figure(figsize=(larghezza / 100, altezza / 100), dpi=100, facecolor=SFONDO)
    FigureCanvasAgg(fig)
    return fig


SFONDO, PANNELLO, TESTO, TENUE, ACCENTO = "#070B18", "#0E1630", "#E8EEF9", "#8FA3C7", "#3DDCFF"
VUOTO = "#2A3555"

FORMATI = {
    "Quadrato (post Instagram e Facebook)": (1080, 1080),
    "Verticale (storie e reel)": (1080, 1350),
    "Orizzontale (sito, presentazioni, X)": (1600, 900),
}


def _poligoni(confini: dict):
    """Un elenco di (nome, anello esterno) per ogni parte di ogni area."""
    parti = []
    for f in confini["features"]:
        g, nome = f["geometry"], f["properties"]["nome"]
        poligoni = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for p in poligoni:
            parti.append((nome, p[0]))
    return parti


def _classe(valore, limiti):
    if valore is None or (isinstance(valore, float) and math.isnan(valore)):
        return None
    for i in range(len(limiti) - 1):
        if valore <= limiti[i + 1]:
            return i
    return len(limiti) - 2


def _fmt(x: float) -> str:
    testo = f"{x:,.2f}" if abs(x) < 10 else f"{x:,.1f}"
    return testo.replace(",", "·").replace(".", ",").replace("·", ".")


def _impagina(formato: str, scala: float = 1.0):
    larghezza, altezza = FORMATI[formato]
    larghezza, altezza = int(larghezza * scala), int(altezza * scala)
    fig = _figura(larghezza, altezza)
    orizzontale = larghezza > altezza
    if orizzontale:
        mappa = fig.add_axes([0.03, 0.08, 0.55, 0.74])
        legenda = fig.add_axes([0.62, 0.16, 0.34, 0.56])
    else:
        alto = 0.66 if altezza > larghezza else 0.6
        mappa = fig.add_axes([0.06, 0.2, 0.62, alto])
        legenda = fig.add_axes([0.70, 0.24, 0.27, alto * 0.75])
    for ax in (mappa, legenda):
        ax.set_facecolor(SFONDO)
        ax.axis("off")
    return fig, mappa, legenda, scala


def _testi(fig, titolo: str, sottotitolo: str, fonte: str, scala: float, periodo: str = ""):
    fig.text(0.05, 0.955, "SPECTRA", color=ACCENTO, fontsize=22 * scala, fontweight="bold", va="top")
    fig.text(0.05, 0.905, titolo, color=TESTO, fontsize=30 * scala, fontweight="bold", va="top")
    fig.text(0.05, 0.85, sottotitolo, color=TENUE, fontsize=17 * scala, va="top")
    testo_periodo = fig.text(0.95, 0.955, periodo, color=ACCENTO, fontsize=26 * scala, fontweight="bold",
                             va="top", ha="right")
    fig.text(0.05, 0.05, f"Fonte: {fonte}", color=TENUE, fontsize=11.5 * scala, va="bottom")
    fig.text(0.95, 0.05, "SPECTRA · Officina Scientifica", color=TESTO, fontsize=13 * scala, va="bottom",
             ha="right", fontweight="bold")
    return testo_periodo


def _legenda(ax, colori: list[str], limiti: list[float], unita: str, scala: float, nota: str = ""):
    n = len(colori)
    for i, colore in enumerate(colori):
        y = i / n
        ax.add_patch(Rectangle((0, y), 0.22, 1 / n * 0.92, facecolor=colore, edgecolor="none"))
        ax.text(0.28, y + 0.46 / n, f"{_fmt(limiti[i])} – {_fmt(limiti[i + 1])}", color=TESTO,
                fontsize=13 * scala, va="center")
    ax.text(0, 1.06, unita, color=TESTO, fontsize=14 * scala, fontweight="bold", va="bottom")
    ax.add_patch(Rectangle((0, -0.12), 0.22, 0.06, facecolor=VUOTO, edgecolor="none"))
    ax.text(0.28, -0.09, nota or "nessun dato", color=TENUE, fontsize=11.5 * scala, va="center")
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.15, 1.12)


def _disegna_terra(ax, terra: dict | None):
    """L'Italia in grigio sopra le zone di mare (solo per le mappe del mare)."""
    if terra:
        parti = _poligoni(terra)
        patch = [Polygon(anello, closed=True) for _, anello in parti]
        ax.add_collection(PatchCollection(patch, facecolor="#1C2747", edgecolor=SFONDO, linewidth=0.4, zorder=3))
        # la vista comprende sia il mare sia tutta l'Italia
        xs = [x for _, a in parti for x, _ in a]
        ys = [y for _, a in parti for _, y in a]
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        ax.set_xlim(min(x0, min(xs) - 0.3), max(x1, max(xs) + 0.3))
        ax.set_ylim(min(y0, min(ys) - 0.3), max(y1, max(ys) + 0.3))


def _disegna_mappa(ax, confini: dict):
    parti = _poligoni(confini)
    patch = [Polygon(anello, closed=True) for _, anello in parti]
    collezione = PatchCollection(patch, edgecolor=SFONDO, linewidth=0.5)
    ax.add_collection(collezione)
    xs = [x for _, a in parti for x, _ in a]
    ys = [y for _, a in parti for _, y in a]
    ax.set_xlim(min(xs) - 0.3, max(xs) + 0.3)
    ax.set_ylim(min(ys) - 0.3, max(ys) + 0.3)
    ax.set_aspect(1 / math.cos(math.radians(42)))
    return collezione, [nome for nome, _ in parti]


def _colori_per_parti(nomi_parti, valori: dict, colori, limiti):
    risultato = []
    for nome in nomi_parti:
        c = _classe(valori.get(nome), limiti)
        risultato.append(VUOTO if c is None else colori[c])
    return risultato


def immagine_mappa(confini: dict, valori: dict, colori: list[str], limiti: list[float], titolo: str,
                   sottotitolo: str, unita: str, fonte: str, formato: str, periodo: str = "", terra: dict | None = None) -> bytes:
    """PNG della mappa a livelli di colore."""
    fig, mappa, legenda, scala = _impagina(formato)
    _testi(fig, titolo, sottotitolo, fonte, scala, periodo)
    collezione, nomi_parti = _disegna_mappa(mappa, confini)
    collezione.set_facecolor(_colori_per_parti(nomi_parti, valori, colori, limiti))
    _disegna_terra(mappa, terra)
    _legenda(legenda, colori, limiti, unita, scala)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", facecolor=SFONDO)
    pass  # figura senza pyplot: la libera il garbage collector
    return buffer.getvalue()


def gif_animazione(confini: dict, fotogrammi: list[tuple[str, dict]], colori: list[str], limiti: list[float],
                   titolo: str, sottotitolo: str, unita: str, fonte: str, formato: str, durata_ms: int = 600,
                   terra: dict | None = None) -> bytes:
    """GIF animata: un fotogramma per periodo (al massimo 80, altrimenti se ne prende uno ogni tanto)."""
    if len(fotogrammi) > 80:
        passo = math.ceil(len(fotogrammi) / 80)
        fotogrammi = fotogrammi[::passo]
    fig, mappa, legenda, scala = _impagina(formato, scala=0.6)
    testo_periodo = _testi(fig, titolo, sottotitolo, fonte, scala)
    collezione, nomi_parti = _disegna_mappa(mappa, confini)
    _disegna_terra(mappa, terra)
    _legenda(legenda, colori, limiti, unita, scala)
    immagini = []
    for etichetta, valori in fotogrammi:
        collezione.set_facecolor(_colori_per_parti(nomi_parti, valori, colori, limiti))
        testo_periodo.set_text(etichetta)
        fig.canvas.draw()
        larghezza, altezza = fig.canvas.get_width_height()
        immagini.append(Image.frombuffer("RGBA", (larghezza, altezza), fig.canvas.buffer_rgba()).convert("RGB")
                        .convert("P", palette=Image.ADAPTIVE, colors=128))
    pass  # figura senza pyplot: la libera il garbage collector
    buffer = io.BytesIO()
    durate = [durata_ms] * (len(immagini) - 1) + [max(durata_ms, 2000)]  # pausa sull'ultimo fotogramma
    immagini[0].save(buffer, format="GIF", save_all=True, append_images=immagini[1:], duration=durate, loop=0,
                     optimize=True)
    return buffer.getvalue()


def immagine_carta(comune: str, sottotitolo: str, righe: list[dict], formato: str = "Verticale (storie e reel)") -> bytes:
    """La carta d'identità ambientale di un comune come immagine.
    righe: dizionari con icona, nome, valore, nota, confronto, colore_confronto."""
    larghezza, altezza = FORMATI[formato]
    fig = _figura(larghezza, altezza)
    scala = larghezza / 1080 if larghezza <= altezza else altezza / 1080
    fig.text(0.06, 0.955, "SPECTRA · Carta d'identità ambientale", color=ACCENTO, fontsize=20 * scala,
             fontweight="bold", va="top")
    fig.text(0.06, 0.91, comune, color=TESTO, fontsize=40 * scala, fontweight="bold", va="top")
    fig.text(0.06, 0.845, sottotitolo, color=TENUE, fontsize=16 * scala, va="top")
    alto, basso = 0.80, 0.11
    passo = (alto - basso) / max(len(righe), 1)
    for i, r in enumerate(righe):
        y = alto - i * passo
        ax = fig.add_axes([0.05, y - passo * 0.9, 0.9, passo * 0.82])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=PANNELLO, edgecolor="none"))
        ax.text(0.03, 0.66, f"{r['icona']}  {r['nome']}" if r.get("icona_testo") else r["nome"], color=TENUE,
                fontsize=15 * scala, va="center")
        ax.text(0.03, 0.28, r["valore"], color=TESTO, fontsize=27 * scala, fontweight="bold", va="center")
        ax.text(0.97, 0.66, r.get("nota", ""), color=TENUE, fontsize=13 * scala, va="center", ha="right")
        ax.text(0.97, 0.28, r.get("confronto", ""), color=r.get("colore_confronto", ACCENTO),
                fontsize=17 * scala, fontweight="bold", va="center", ha="right")
    fig.text(0.06, 0.045, "Dati: Copernicus, NASA, NOAA via Google Earth Engine", color=TENUE, fontsize=12 * scala)
    fig.text(0.94, 0.045, "SPECTRA · Officina Scientifica", color=TESTO, fontsize=13 * scala, ha="right",
             fontweight="bold")
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", facecolor=SFONDO)
    pass  # figura senza pyplot: la libera il garbage collector
    return buffer.getvalue()
