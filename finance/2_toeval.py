"""Oefening 2: hoe goed lijkt een strategie die nergens op gebaseerd is?

Gebruik:  python 2_toeval.py pad/naar/machine-learning-for-trading

Vergelijkt op S&P 500-aandelen (2017-2021):
  - alle aandelen gelijk gewogen
  - momentum: elke maand de 50 aandelen met het hoogste rendement over de
    afgelopen 12 maanden, de laatste maand overgeslagen
  - 1000 strategieen die elke maand 50 aandelen loten

Het signaal gebruikt koersen tot en met de laatste handelsdag van maand t; het
rendement telt pas vanaf de slotkoers van die dag. Data: AlgoSeek LLC
(algoseek.com), meegeleverd in de repo en daarom niet hierheen gekopieerd.
"""
import sys
from pathlib import Path

import numpy as np
import polars as pl

AANTAL, LOTERIJEN, KOSTEN, SEED = 50, 1000, 0.0010, 1  # kosten: 10 bp per verhandelde euro


def maandpaneel(repo):
    pad = Path(repo) / "data/equities/market/sp500/daily_bars.parquet"
    # sec_id in plaats van symbol: tickers worden hergebruikt na fusies.
    koers = (
        pl.read_parquet(pad)
        .with_columns(maand=pl.col("date").dt.truncate("1mo"),
                      koers=pl.col("close") * pl.col("adj_factor"))
        .sort("date")
    )
    maanden = koers.group_by("maand").agg(slotdag=pl.col("date").max()).sort("maand")
    laatste = koers.group_by("maand", "sec_id").agg(pl.col("koers", "date").last())
    breed = laatste.pivot(on="sec_id", index="maand", values="koers").sort("maand")
    dagen = laatste.pivot(on="sec_id", index="maand", values="date").sort("maand").select(breed.columns)
    slot = breed.drop("maand").to_numpy().astype(float)
    # Alleen kiesbaar als het aandeel op de laatste handelsdag nog in de index zat.
    lid = dagen.drop("maand").select(
        (pl.all() == maanden["slotdag"]).fill_null(False)).to_numpy()
    return maanden["maand"].to_list(), slot, lid


def simuleer(score, slot, lid, start, kosten):
    """Maandrendementen; score[t] bepaalt wat van einde maand t tot t+1 wordt gehouden."""
    oud, uit, omzet = np.zeros(slot.shape[1]), [], []
    for t in range(start, len(slot) - 1):
        s = np.where(lid[t] & np.isfinite(score[t]), score[t], -np.inf)
        keus = np.argsort(-s)[:AANTAL]
        keus = keus[np.isfinite(s[keus])]
        nieuw = np.zeros_like(oud)
        nieuw[keus] = 1 / len(keus)
        # Valt een aandeel halverwege uit de index, dan telt de laatste koers;
        # ontbreekt de hele volgende maand, dan is het rendement 0.
        r = np.nan_to_num(slot[t + 1] / slot[t] - 1)
        verhandeld = np.abs(nieuw - oud).sum()
        bruto = nieuw @ r
        uit.append(bruto - kosten * verhandeld)
        omzet.append(verhandeld)
        oud = nieuw * (1 + r) / (1 + bruto)
    return np.array(uit), np.mean(omzet)


def sharpe(r):
    """Geannualiseerd, zonder aftrek van de risicovrije rente."""
    return r.mean() / r.std(ddof=1) * np.sqrt(12)


def regel(naam, r, omzet=None):
    jaar = np.prod(1 + r) ** (12 / len(r)) - 1
    print(f"{naam:<28}{jaar:>8.1%}{sharpe(r):>9.2f}" + (f"{omzet:>10.0%}" if omzet is not None else ""))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    maanden, slot, lid = maandpaneel(sys.argv[1])
    start = 12
    momentum = np.full_like(slot, np.nan)
    momentum[12:] = slot[11:-1] / slot[:-12] - 1

    alles = []
    for t in range(start, len(slot) - 1):
        alles.append(np.nan_to_num(slot[t + 1] / slot[t] - 1)[lid[t]].mean())
    alles = np.array(alles)
    mom, omzet = simuleer(momentum, slot, lid, start, KOSTEN)
    mom_bruto, _ = simuleer(momentum, slot, lid, start, 0)

    rng = np.random.default_rng(SEED)
    loterij = [simuleer(rng.random(slot.shape), slot, lid, start, 0)[0] for _ in range(LOTERIJEN)]
    scores = np.array([sharpe(r) for r in loterij])

    print(f"{maanden[start + 1]:%Y-%m} t/m {maanden[-1]:%Y-%m}, {len(mom)} maanden\n")
    print(f"{'':<28}{'per jaar':>8}{'Sharpe':>9}{'omzet/mnd':>10}")
    regel("Alles gelijk gewogen, bruto", alles)
    regel("Momentum, bruto", mom_bruto, omzet)
    regel(f"Momentum, na {KOSTEN * 1e4:.0f} bp", mom, omzet)
    regel("Loterij, mediaan (bruto)", loterij[np.argsort(scores)[LOTERIJEN // 2]])
    regel("Loterij, beste (bruto)", loterij[scores.argmax()])
    print(f"\nLoterijen met een hogere Sharpe dan momentum bruto: {(scores > sharpe(mom_bruto)).mean():.0%}")
    verschil = mom_bruto - alles
    t = verschil.mean() / verschil.std(ddof=1) * np.sqrt(len(verschil))
    print(f"t-waarde van momentum bruto min gelijk gewogen: {t:.2f} (onder 2: niet van toeval te onderscheiden)")
