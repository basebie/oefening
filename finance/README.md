# Drie finance-repo's getest

Getest op 1 januari 2027.

| Repo | Wat het is | Oordeel voor een student |
|---|---|---|
| [machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading) | Code bij een boek van 27 hoofdstukken | Inhoudelijk de sterkste, maar pas na statistiek en Python. Begin bij hoofdstuk 16. |
| [FinceptTerminal](https://github.com/Fincept-Corporation/FinceptTerminal) | Desktopprogramma met koersen, DCF, opties en backtests | Bruikbaar om uitkomsten te controleren. Vereist een account. |
| [awesome-quant](https://github.com/wilsonfreitas/awesome-quant) | Lijst met links, geen software | Naslagwerk. Een vermelding is geen keurmerk. |

## Draaien

Vanuit deze map:

```bash
pip install polars numpy
git clone --depth 1 https://github.com/Fincept-Corporation/FinceptTerminal ../../FinceptTerminal
git clone --depth 1 https://github.com/stefan-jansen/machine-learning-for-trading ../../ml4t
python 1_dcf.py ../../FinceptTerminal
python 2_toeval.py ../../ml4t
```

## Oefening 1: DCF

Reken de basisuitkomst (21,56 per aandeel) na in Excel, met de aannames bovenaan `1_dcf.py`.
Voorspel daarna de nieuwe waarde voordat je één aanname aanpast.

Vraag: 76% van de ondernemingswaarde komt uit de jaren na de prognose. Wat zegt een koersdoel
op de cent nauwkeurig dan nog?

## Oefening 2: vaardigheid of toeval

`2_toeval.py` zet een momentumstrategie naast 1000 strategieën die aandelen loten.

1. Waarom heeft de beste loterij een Sharpe van 1,03 zonder enige voorspellende waarde?
2. Wat gebeurt er met dat maximum bij 10 en bij 5000 loterijen (`LOTERIJEN`)? Voorspel eerst.
3. Wat moet je dus weten voordat je een Sharpe uit een video gelooft?

Beperkingen: 47 maanden in één marktperiode, één variant van momentum en alleen handelskosten van
10 basispunten. Dit toont niet aan dat momentum nooit werkt.

Koersdata: © AlgoSeek LLC ([algoseek.com](https://algoseek.com)), meegeleverd in de repo van het
boek en hier niet gekopieerd.
