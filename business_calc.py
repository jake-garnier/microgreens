#!/usr/bin/env python3
"""
Microgreens Greenhouse Business Calculator
==========================================
Reads equipment/cost configuration from a greenhouse 3D file's SETUP dict,
then computes CAPEX, OPEX, revenue, profitability, and break-even.

Usage:
    python business_calc.py                                 # original setup
    python business_calc.py --setup greenhouse_3d_lean.py   # lean setup
    python business_calc.py --setup greenhouse_3d_lean.py --conservative
    python business_calc.py --setup greenhouse_3d_lean.py --optimistic
    python business_calc.py --setup greenhouse_3d_lean.py --subsidy

Research basis for key operational parameters:
  - Lighting:     24h continuous LED → +21-93% yield vs 16h, -8-38% electricity/kg
                  (Lanoue et al. 2022, Frontiers in Plant Science)
  - Nutrients:    50% Hoagland's = same yield at half nutrient cost
                  (Bantis & Koukounaras 2024, Scientia Horticulturae)
  - Substrate:    Peat-based medium: highest yield for most species
                  (Horticulturae 2024, MDPI)
  - Species mix:  Radish highest yield (2,259 g/m²); radish/sunflower/pea/broccoli
                  are top-4 by yield and/or consumer acceptance
                  (Di Gioia et al. 2023, Frontiers in Plant Science)
  - Temperature:  17-20°C optimal; >22°C = 35-40% yield loss per degree
                  (Dubey et al. 2024, Plants; Lone et al. 2024, Heliyon)
  - Cold chain:   5°C → 14-day shelf life; 10°C → 4 days; 15°C → 2 days
                  (Dayarathna et al. 2023, Life)
  - Capacity:     Running at full capacity is the single biggest profit lever;
                  min→max settings = 22× yield difference at similar fixed cost
                  (Parkes et al. 2023, Scientific Reports)
"""

import argparse
import importlib.util
import os
import sys


# ============================================================================
# LOAD SETUP FROM GREENHOUSE FILE
# ============================================================================
def load_setup(filepath):
    """Import SETUP dict from a greenhouse file without launching the 3D app."""
    filepath = os.path.abspath(filepath)
    spec = importlib.util.spec_from_file_location("greenhouse_setup", filepath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.SETUP


# ============================================================================
# CALCULATIONS
# ============================================================================
def calc_blended_price(setup):
    return sum(price * pct for price, pct in setup["channel_mix"].values())


def calc_total_tray_slots(setup):
    return setup["num_racks"] * setup["tiers_per_rack"] * setup["trays_per_tier"]


def calc_cycles_per_month(setup):
    return 30 / setup["crop_cycle_days"]


def calc_monthly_trays(setup, utilization=1.0):
    return calc_total_tray_slots(setup) * calc_cycles_per_month(setup) * utilization


def calc_monthly_packs(setup, trays):
    total = 0
    for name, (*_, packs_per_tray, pct) in setup["varieties"].items():
        total += trays * pct * packs_per_tray
    return total


def calc_monthly_seed_cost(setup, trays):
    total = 0
    for name, (seed_g, cost_kg, *_, pct) in setup["varieties"].items():
        variety_trays = trays * pct
        seed_kg = (seed_g * variety_trays) / 1000
        total += seed_kg * cost_kg
    return total


def calc_total_capex(setup):
    subtotal = sum(sum(items.values()) for items in setup["capex"].values())
    contingency = subtotal * setup["capex_contingency_pct"]
    return subtotal, contingency, subtotal + contingency


def calc_subsidy(setup):
    """Calculate government subsidy amount for eligible CAPEX items."""
    sub = setup.get("subsidy")
    if not sub:
        return 0, 0, []

    ineligible = set(sub.get("ineligible_items", []))
    eligible_total = 0
    eligible_items = []

    for category, items in setup["capex"].items():
        for name, cost in items.items():
            if name not in ineligible:
                eligible_total += cost
                eligible_items.append((name, cost))

    subsidy_amount = min(eligible_total * sub["rate"], sub["max_usd"])
    return eligible_total, subsidy_amount, eligible_items


def calc_monthly_opex(setup, utilization=1.0):
    trays = calc_monthly_trays(setup, utilization)
    packs = calc_monthly_packs(setup, trays)

    seed_cost = calc_monthly_seed_cost(setup, trays)
    media_cost = trays * setup["media_per_tray"]
    nutrient_cost = trays * setup["nutrients_per_tray"]
    packaging_cost = packs * setup["packaging_per_pack"]

    shipped_packs = packs * setup["shipped_pct"]
    shipping_boxes = shipped_packs / setup["packs_per_shipping_box"]
    shipping_cost = shipping_boxes * setup["shipping_per_box"] * (1 - setup["shipping_volume_discount"])

    fixed = sum(setup["monthly_fixed"].values())
    variable = (seed_cost + media_cost + nutrient_cost + packaging_cost
                + shipping_cost + setup["samples_monthly"])

    return {
        "fixed": fixed,
        "seeds": seed_cost,
        "media": media_cost,
        "nutrients": nutrient_cost,
        "packaging": packaging_cost,
        "shipping": shipping_cost,
        "samples": setup["samples_monthly"],
        "variable": variable,
        "total": fixed + variable,
        "trays": trays,
        "packs": packs,
    }


def calc_monthly_revenue(setup, utilization=1.0):
    trays = calc_monthly_trays(setup, utilization)
    packs = calc_monthly_packs(setup, trays)
    return packs * calc_blended_price(setup)


# ============================================================================
# FORMATTING
# ============================================================================
def fmt(n):
    return f"${n:,.0f}" if n >= 0 else f"-${abs(n):,.0f}"

def fmt2(n):
    return f"${n:,.2f}" if n >= 0 else f"-${abs(n):,.2f}"


# ============================================================================
# REPORT
# ============================================================================
def print_report(setup, scenario="baseline", use_subsidy=False):
    w = 70
    total_slots = calc_total_tray_slots(setup)
    gh_area = setup["greenhouse_width"] * setup["greenhouse_length"]

    print("=" * w)
    print("  MICROGREENS GREENHOUSE BUSINESS CALCULATOR")
    print(f"  Setup: {setup['name']}")
    print(f"  Scenario: {scenario.upper()}")
    if use_subsidy:
        print(f"  Subsidy: {setup['subsidy']['name']}")
    print(f"  Greenhouse: {setup['greenhouse_width']}m x {setup['greenhouse_length']}m = {gh_area:.0f} sqm")
    print(f"  Racks: {setup['num_racks']} x {setup['tiers_per_rack']} tiers = {total_slots} tray slots")
    print(f"  Shipping: {setup['shipped_pct']:.0%} to Tokyo, {1-setup['shipped_pct']:.0%} local")
    print(f"  Currency: USD (converted from JPY at 153:1)")
    print("=" * w)

    # --- CAPEX ---
    print(f"\n{'─' * w}")
    print("  UPFRONT CAPITAL COSTS (CAPEX)")
    print(f"{'─' * w}")
    subtotal, contingency, total_capex = calc_total_capex(setup)
    for category, items in setup["capex"].items():
        cat_total = sum(items.values())
        print(f"\n  {category}:")
        for name, cost in items.items():
            print(f"    {name:<38} {fmt(cost):>14}")
        print(f"    {'Subtotal':<38} {fmt(cat_total):>14}")

    pct_label = f"Contingency ({int(setup['capex_contingency_pct']*100)}%)"
    print(f"\n  {'Subtotal (all categories)':<40} {fmt(subtotal):>14}")
    print(f"  {pct_label:<40} {fmt(contingency):>14}")
    print(f"  {'TOTAL CAPEX':<40} {fmt(total_capex):>14}")

    # --- Subsidy ---
    net_capex = total_capex
    if use_subsidy:
        eligible_total, subsidy_amount, _ = calc_subsidy(setup)
        sub = setup["subsidy"]
        print(f"\n  {'─' * (w - 2)}")
        print(f"  GOVERNMENT SUBSIDY: {sub['name']}")
        print(f"  {'─' * (w - 2)}")
        print(f"  {'Eligible CAPEX items':<40} {fmt(eligible_total):>14}")
        print(f"  {'Subsidy rate':<40} {sub['rate']:>13.0%}")
        print(f"  {'Max subsidy (¥10M)':<40} {fmt(sub['max_usd']):>14}")
        print(f"  {'SUBSIDY AMOUNT':<40} {fmt(subsidy_amount):>14}")
        net_capex = total_capex - subsidy_amount
        print(f"  {'YOUR OUT-OF-POCKET CAPEX':<40} {fmt(net_capex):>14}")

    # --- Monthly OPEX ---
    util = setup["steady_state_utilization"]
    print(f"\n{'─' * w}")
    print(f"  MONTHLY OPERATING COSTS (at {util:.0%} utilization)")
    print(f"{'─' * w}")
    opex = calc_monthly_opex(setup, util)

    print(f"\n  Fixed Costs:")
    for name, cost in setup["monthly_fixed"].items():
        print(f"    {name:<38} {fmt(cost):>14}")
    print(f"    {'Total Fixed':<38} {fmt(opex['fixed']):>14}")

    shipped_label = f" ({setup['shipped_pct']:.0%} shipped)" if setup["shipped_pct"] < 1.0 else ""
    disc_pct = int(setup["shipping_volume_discount"] * 100)
    ship_label = f"Shipping (Yamato Cool, -{disc_pct}% contract){shipped_label}"

    print(f"\n  Variable Costs ({opex['trays']:.0f} trays/mo, {opex['packs']:.0f} packs/mo):")
    print(f"    {'Seeds':<38} {fmt(opex['seeds']):>14}")
    print(f"    {'Growing media':<38} {fmt(opex['media']):>14}")
    print(f"    {'Nutrients':<38} {fmt(opex['nutrients']):>14}")
    print(f"    {'Packaging':<38} {fmt(opex['packaging']):>14}")
    print(f"    {ship_label:<38} {fmt(opex['shipping']):>14}")
    print(f"    {'Marketing samples':<38} {fmt(opex['samples']):>14}")
    print(f"    {'Total Variable':<38} {fmt(opex['variable']):>14}")

    print(f"\n  {'TOTAL MONTHLY OPEX':<40} {fmt(opex['total']):>14}")

    # --- Revenue ---
    print(f"\n{'─' * w}")
    print("  REVENUE & PRICING")
    print(f"{'─' * w}")
    blended = calc_blended_price(setup)
    print(f"\n  Channel Mix:")
    for channel, (price, pct) in setup["channel_mix"].items():
        print(f"    {channel:<25} {fmt2(price):>8}/pack  ({pct:.0%} of sales)")
    print(f"    {'Blended average':<25} {fmt2(blended):>8}/pack")

    rev = calc_monthly_revenue(setup, util)
    print(f"\n  Monthly Revenue ({util:.0%} util): {fmt(rev):>14}")

    # --- Profitability ---
    print(f"\n{'─' * w}")
    print("  PROFITABILITY (Steady State)")
    print(f"{'─' * w}")
    profit = rev - opex["total"]
    margin = profit / rev * 100 if rev > 0 else 0
    print(f"\n  {'Monthly Revenue':<40} {fmt(rev):>14}")
    print(f"  {'Monthly OPEX':<40} {fmt(opex['total']):>14}")
    print(f"  {'Monthly Profit':<40} {fmt(profit):>14}")
    print(f"  {'Net Margin':<40} {margin:>13.1f}%")
    print(f"\n  {'Annual Revenue':<40} {fmt(rev * 12):>14}")
    print(f"  {'Annual OPEX':<40} {fmt(opex['total'] * 12):>14}")
    print(f"  {'Annual Profit':<40} {fmt(profit * 12):>14}")

    # --- Ramp-Up ---
    print(f"\n{'─' * w}")
    print("  YEAR 1 RAMP-UP PROJECTION")
    print(f"{'─' * w}")
    print(f"\n  {'Period':<20} {'Util':>6} {'Revenue':>14} {'OPEX':>14} {'Profit':>14}")
    print(f"  {'─'*20} {'─'*6} {'─'*14} {'─'*14} {'─'*14}")

    y1_rev = 0
    y1_opex = 0
    month_num = 0
    for months, u in setup["ramp_up"]:
        m_rev = calc_monthly_revenue(setup, u)
        m_opex = calc_monthly_opex(setup, u)["total"]
        m_profit = m_rev - m_opex
        y1_rev += m_rev * months
        y1_opex += m_opex * months
        label = f"Mo {month_num+1}-{month_num+months}"
        print(f"  {label:<20} {u:>5.0%} {fmt(m_rev):>14} {fmt(m_opex):>14} {fmt(m_profit):>14}  /mo")
        month_num += months

    y1_profit = y1_rev - y1_opex
    print(f"\n  {'Year 1 Total':<20}       {fmt(y1_rev):>14} {fmt(y1_opex):>14} {fmt(y1_profit):>14}")
    capex_label = "Less CAPEX (after subsidy)" if use_subsidy else "Less CAPEX"
    print(f"  {capex_label:<20}       {'':>14} {'':>14} {fmt(-net_capex):>14}")
    net_y1 = y1_profit - net_capex
    print(f"  {'Net Year 1':<20}       {'':>14} {'':>14} {fmt(net_y1):>14}")

    # --- Break-Even ---
    print(f"\n{'─' * w}")
    print("  BREAK-EVEN ANALYSIS")
    print(f"{'─' * w}")
    fixed_monthly = opex["fixed"]
    var_per_pack = opex["variable"] / opex["packs"] if opex["packs"] > 0 else 0
    contribution = blended - var_per_pack
    be_packs = fixed_monthly / contribution if contribution > 0 else float("inf")
    packs_per_tray = opex["packs"] / opex["trays"] if opex["trays"] > 0 else 1
    be_trays = be_packs / packs_per_tray
    be_pct = be_trays / (calc_total_tray_slots(setup) * calc_cycles_per_month(setup)) * 100

    print(f"\n  {'Variable cost per pack':<40} {fmt2(var_per_pack):>14}")
    print(f"  {'Blended revenue per pack':<40} {fmt2(blended):>14}")
    print(f"  {'Contribution margin per pack':<40} {fmt2(contribution):>14}")
    print(f"  {'Break-even packs/month':<40} {be_packs:>14,.0f}")
    print(f"  {'Break-even trays/month':<40} {be_trays:>14,.0f}")
    print(f"  {'Break-even capacity %':<40} {be_pct:>13.1f}%")

    if profit > 0:
        payback_months = net_capex / profit
        payback_label = "CAPEX payback (after subsidy)" if use_subsidy else "CAPEX payback (from steady state)"
        print(f"  {payback_label:<40} {payback_months:>11.1f} mo")

    # --- Seasonal Risk ---
    print(f"\n{'─' * w}")
    print("  SEASONAL RISK: SUMMER YIELD PENALTY (Dubey 2024, Lone 2024)")
    print(f"{'─' * w}")
    summer_penalty = 0.35  # conservative: 35% yield loss if temp exceeds 22°C
    summer_rev = rev * (1 - summer_penalty)
    summer_profit = summer_rev - opex["total"]
    print(f"\n  Nagano summer (Jul-Aug) without HVAC cooling:")
    print(f"  {'Yield penalty above 22°C':<40} {'35-40%':>14}")
    print(f"  {'Summer monthly revenue (at penalty)':<40} {fmt(summer_rev):>14}")
    print(f"  {'Summer monthly profit':<40} {fmt(summer_profit):>14}")
    print(f"  → HVAC investment is essential: prevents {fmt(rev - summer_rev)}/mo revenue loss")
    print(f"\n  Cold chain requirement (Dayarathna 2023):")
    print(f"  {'Storage at 5°C → shelf life':<40} {'14 days':>14}")
    print(f"  {'Storage at 10°C → shelf life':<40} {'4 days':>14}")
    print(f"  {'Storage at 15°C → shelf life':<40} {'2 days':>14}")
    print(f"  → Walk-in cooler at 2-8°C is non-negotiable for Tokyo distribution")
    print(f"\n{'=' * w}")


# ============================================================================
# SCENARIO MODIFIERS
# ============================================================================
def apply_scenario(setup, scenario):
    """Return a modified copy of setup for conservative/optimistic scenarios."""
    s = {k: (dict(v) if isinstance(v, dict) else v) for k, v in setup.items()}
    # Deep copy nested capex
    s["capex"] = {cat: dict(items) for cat, items in setup["capex"].items()}
    s["channel_mix"] = dict(setup["channel_mix"])
    s["monthly_fixed"] = dict(setup["monthly_fixed"])
    s["ramp_up"] = list(setup["ramp_up"])

    if scenario == "conservative":
        s["channel_mix"] = {
            "Restaurant/Hotel":  (2.61, 0.30),
            "Wholesale Market":  (1.63, 0.40),
            "Retail/Specialty":  (3.27, 0.20),
            "Online/Direct":     (3.92, 0.10),
        }
        s["shipping_volume_discount"] = max(0, s["shipping_volume_discount"] - 0.10)
        s["steady_state_utilization"] = min(s["steady_state_utilization"], 0.75)
        s["capex_contingency_pct"] = 0.20

    elif scenario == "optimistic":
        s["channel_mix"] = {
            "Restaurant/Hotel":  (3.92, 0.45),
            "Wholesale Market":  (2.29, 0.15),
            "Retail/Specialty":  (4.58, 0.25),
            "Online/Direct":     (5.23, 0.15),
        }
        s["shipping_volume_discount"] = min(0.30, s["shipping_volume_discount"] + 0.10)
        s["steady_state_utilization"] = min(0.95, s["steady_state_utilization"] + 0.05)
        s["capex_contingency_pct"] = 0.05

    return s


# ============================================================================
# MAIN
# ============================================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Microgreens Business Calculator")
    parser.add_argument("--setup", default="greenhouse_3d.py",
                        help="Path to greenhouse file containing SETUP dict (default: greenhouse_3d.py)")
    parser.add_argument("--conservative", action="store_true",
                        help="Conservative scenario (lower prices, higher costs)")
    parser.add_argument("--optimistic", action="store_true",
                        help="Optimistic scenario (higher prices, lower costs)")
    parser.add_argument("--subsidy", action="store_true",
                        help="Apply government subsidy (経営発展支援事業, 75%% covered, max ¥10M)")
    args = parser.parse_args()

    setup = load_setup(args.setup)

    if args.conservative:
        scenario = "conservative"
    elif args.optimistic:
        scenario = "optimistic"
    else:
        scenario = "baseline"

    setup = apply_scenario(setup, scenario)
    print_report(setup, scenario, use_subsidy=args.subsidy)
