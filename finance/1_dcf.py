"""Oefening 1: een DCF, zelf uitgerekend en vergeleken met FinceptTerminal.

Gebruik:  python 1_dcf.py [pad/naar/FinceptTerminal]
Zonder pad draait alleen de eigen berekening. De invoer is een verzonnen bedrijf.
"""
import sys
from pathlib import Path

# --- Aannames: pas deze aan, maar voorspel eerst de uitkomst -----------------
RISICOVRIJ, MARKTPREMIE, BETA = 0.03, 0.05, 1.2
RENTE_SCHULD, BELASTING = 0.05, 0.25
MARKTWAARDE_EV, MARKTWAARDE_VV = 800.0, 200.0  # miljoen
EBIT, AFSCHRIJVING, CAPEX, DELTA_NWC = 100.0, 20.0, 30.0, 5.0
GROEI = [0.08, 0.07, 0.06, 0.05, 0.04]
EINDGROEI = 0.02
KAS, SCHULD, AANDELEN = 50.0, 200.0, 50.0
# -----------------------------------------------------------------------------


def wacc():
    kosten_ev = RISICOVRIJ + BETA * MARKTPREMIE  # CAPM
    kosten_vv = RENTE_SCHULD * (1 - BELASTING)
    totaal = MARKTWAARDE_EV + MARKTWAARDE_VV
    return MARKTWAARDE_EV / totaal * kosten_ev + MARKTWAARDE_VV / totaal * kosten_vv


def waardeer(w, eindgroei):
    """Geeft (waarde per aandeel, aandeel van de eindwaarde in de ondernemingswaarde)."""
    fcf = EBIT * (1 - BELASTING) + AFSCHRIJVING - CAPEX - DELTA_NWC
    contant = 0.0
    for jaar, groei in enumerate(GROEI, 1):
        fcf *= 1 + groei
        contant += fcf / (1 + w) ** jaar
    eindwaarde = fcf * (1 + eindgroei) / (w - eindgroei) / (1 + w) ** len(GROEI)
    onderneming = contant + eindwaarde
    return (onderneming + KAS - SCHULD) / AANDELEN, eindwaarde / onderneming


def fincept(repo):
    sys.path.insert(0, str(Path(repo) / "fincept-qt/scripts/Analytics/corporateFinance/valuation"))
    from dcf_model import DCFModel

    uit = DCFModel("Voorbeeld").comprehensive_dcf(
        wacc_inputs=dict(
            risk_free_rate=RISICOVRIJ, market_risk_premium=MARKTPREMIE, beta=BETA,
            cost_of_debt=RENTE_SCHULD, tax_rate=BELASTING,
            market_value_equity=MARKTWAARDE_EV, market_value_debt=MARKTWAARDE_VV),
        fcf_inputs=dict(ebit=EBIT, tax_rate=BELASTING, depreciation=AFSCHRIJVING,
                        capex=CAPEX, change_in_nwc=DELTA_NWC),
        growth_rates=GROEI, terminal_growth_rate=EINDGROEI,
        balance_sheet=dict(cash=KAS, debt=SCHULD), shares_outstanding=AANDELEN)
    return uit["summary"]["price_per_share"]


if __name__ == "__main__":
    w = wacc()
    prijs, aandeel = waardeer(w, EINDGROEI)
    print(f"WACC                       {w:.2%}")
    print(f"Waarde per aandeel         {prijs:.2f}")
    print(f"Waarvan uit de eindwaarde  {aandeel:.0%} van de ondernemingswaarde")
    if len(sys.argv) > 1:
        ander = fincept(sys.argv[1])
        print(f"FinceptTerminal            {ander:.2f}  (verschil {abs(ander - prijs):.1e})")

    print("\nWaarde per aandeel bij andere aannames")
    groeien = [EINDGROEI - 0.01, EINDGROEI, EINDGROEI + 0.01]
    print("WACC \\ eindgroei " + "".join(f"{g:>9.1%}" for g in groeien))
    for dw in (-0.01, 0, 0.01):
        print(f"{w + dw:>16.2%} " + "".join(f"{waardeer(w + dw, g)[0]:>9.2f}" for g in groeien))
