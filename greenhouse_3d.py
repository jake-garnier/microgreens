"""
Commercial Microgreens Greenhouse — Interactive 3D Layout (Original Full Setup)
================================================================================
Full commercial setup with conveyors, automation, RO water, CO2 enrichment.

Greenhouse: 8m wide x 30m long x 4m ridge height (mid-scale pipe house)
Equipment includes: vertical grow racks with LED lighting, automated seeder,
  mechanical harvester, bubble wash tank, spin dryer, packaging station,
  walk-in cooler, nutrient tanks, RO/UV water treatment, HVAC, dehumidifier,
  HAF fans, CO2 generator, exhaust fans, environmental sensors, and conveyors.

Controls:
  Right-click + drag  = Orbit / Rotate
  Middle-click + drag = Pan
  Scroll wheel        = Zoom

Install:  pip install ursina
Run:      python greenhouse_3d.py
"""

# ============================================================================
# SETUP CONFIGURATION — read by business_calc.py
# ============================================================================
SETUP = {
    "name": "Original Full Setup",
    "description": "Full commercial setup with conveyors, automation, RO water, CO2 enrichment. "
                   "Research-optimized: 24h continuous LED lighting, peat substrate, "
                   "high-yield species mix (Di Gioia 2023, Lanoue 2022, Bantis 2024).",

    # Greenhouse dimensions (meters)
    "greenhouse_width": 8.0,
    "greenhouse_length": 30.0,

    # Racks
    "num_racks": 9,
    "tiers_per_rack": 4,
    "trays_per_tier": 10,

    # Crop cycle
    "crop_cycle_days": 12,

    # CAPEX (USD)
    "capex": {
        "Greenhouse Structure": {
            "Pipe house frame (8m x 30m)":     15_690,
            "Polycarbonate/film covering":       3_920,
            "Foundation & concrete floor":       7_840,
            "Ventilation system":                2_290,
            "Roll-up side vents":                  980,
            "Entry door & pest screen":            650,
        },
        "Growing Equipment": {
            "Wire shelving racks x9 (3 units each)": 3_240,
            "LED grow strips (72, generic full-spectrum)": 2_160,
            "Flood trays (500)":                 1_630,
            "Growing media (initial)":             520,
            "Seeding workbench & tools":         1_310,
            "Germination/blackout racks x3":     1_180,
        },
        "Climate Control": {
            "Mini-split HVAC x2":               3_920,
            "Commercial dehumidifier":             980,
            "CO2 generator":                       520,
            "Environmental controller":          1_630,
            "Propane tank & regulator":            330,
        },
        "Water & Nutrients": {
            "RO water system (400 GPD)":         1_310,
            "UV sterilizer":                       390,
            "Nutrient tanks x2 (A/B)":             260,
            "Dosing pump system":                1_180,
            "Plumbing & fittings":                 650,
        },
        "Harvest & Post-Harvest": {
            "Mechanical harvester":              1_960,
            "Bubble wash tank":                    980,
            "Spin dryer (commercial)":             520,
            "Packaging table (stainless)":         390,
            "Digital scale":                       200,
            "Clamshell packaging machine":       1_310,
            "Tray washer":                         330,
            "Walk-in cooler (prefab)":           5_230,
        },
        "Transport & Logistics": {
            "Insulated shipping boxes (200)":      650,
            "Gel ice packs (300 units)":            290,
            "Packaging supplies (3-month)":        780,
        },
        "Misc": {
            "Main aisle conveyor (12m)":         2_610,
            "Feeder conveyors x6":               1_180,
            "Rolling carts x3":                    590,
            "Seed storage cabinet":                330,
            "Business setup costs":                980,
        },
    },
    "capex_contingency_pct": 0.10,

    # Government subsidy: 経営発展支援事業 (Management Development Support)
    # National 1/2 + Prefecture 1/4 = 75% covered, max ¥10M (~$65,359)
    # Requires: certified new farmer (認定新規就農者), under 50, within 3 years
    "subsidy": {
        "name": "経営発展支援事業 (Management Development Support)",
        "rate": 0.75,
        "max_usd": 65_359,    # ¥10,000,000 / 153
        "ineligible_items": [  # consumables + admin — not reimbursable
            "Flood trays (500)",
            "Growing media (initial)",
            "Insulated shipping boxes (200)",
            "Gel ice packs (300 units)",
            "Packaging supplies (3-month)",
            "Business setup costs",
        ],
    },

    # Monthly fixed costs (USD)
    "monthly_fixed": {
        "Electricity (LED, 72x40W, 24h/day)":   332,  # 24h CL: +47% cost but +21-93% yield (Lanoue 2022)
        "Electricity (HVAC, avg)":               353,
        "Electricity (fans, pumps, cooler)":     353,
        "Water":                                  39,
        "Propane (CO2 + heating)":                78,
        "Insurance (JA kyosai)":                  98,
        "Equipment maintenance reserve":         131,
        "Accounting":                             65,
        "Transport to greenhouse":                65,
        "Website & online presence":              33,
        "Phone/communication":                    33,
    },

    # Variable costs
    "media_per_tray": 0.20,         # peat-based medium (Bantis 2024: highest yield substrate)
    "nutrients_per_tray": 0.05,    # 50% Hoagland's = same yield at half cost (Bantis 2024)
    "packaging_per_pack": 0.16,       # clamshell + label for all packs
    "shipping_per_box": 13.73,        # Yamato Cool TA-Q-BIN Nagano->Tokyo
    "packs_per_shipping_box": 72,     # size 100-120 box
    "shipped_pct": 1.0,              # 100% shipped to Tokyo
    "shipping_volume_discount": 0.15, # 15% volume contract
    "samples_monthly": 65,

    # Varieties: (seed_g/tray, seed_cost_$/kg, harvest_g/tray, packs/tray, % of trays)
    # Mix optimized for yield/tray (Di Gioia 2023): radish highest at 2,259 g/m²,
    # sunflower & pea high yield, broccoli best nutraceutical premium.
    # Shiso/cilantro reduced: low yield, high seed cost, low priority.
    "varieties": {
        "Sunflower":      (125, 5.23,   600, 15, 0.18),  # high yield, large seed +2%
        "Pea Shoots":     (280, 3.92,   600, 15, 0.16),  # high fresh weight/tray
        "Daikon Radish":  (28,  19.61,  450, 12, 0.18),  # highest yield species +6%
        "Broccoli":       (13,  52.29,  280,  7, 0.12),  # nutraceutical premium +2%
        "Shiso":          (12,  78.43,  170,  4, 0.03),  # low yield, high seed cost -3%
        "Amaranth":       (10,  39.22,  200,  5, 0.05),  # medium -1%
        "Basil":          (10,  52.29,  200,  5, 0.05),  # medium -1%
        "Mustard":        (15,  26.14,  350, 10, 0.07),  # good yield, low seed cost +1%
        "Cilantro":       (20,  32.68,  250,  7, 0.03),  # slow germinator, reduce -3%
        "Mizuna":         (12,  32.68,  300,  8, 0.07),  # top consumer preference +1%
        "Other/Seasonal": (15,  39.22,  250,  7, 0.06),  # flex allocation -4%
    },

    # Channel mix: (price_per_pack, % of sales)
    "channel_mix": {
        "Restaurant/Hotel":  (3.27, 0.40),
        "Wholesale Market":  (1.96, 0.30),
        "Retail/Specialty":  (3.92, 0.20),
        "Online/Direct":     (4.58, 0.10),
    },

    # Ramp-up: (months, utilization)
    "ramp_up": [
        (3, 0.25),
        (3, 0.50),
        (3, 0.70),
        (3, 0.85),
    ],
    "steady_state_utilization": 0.90,
}


# ============================================================================
# 3D RENDERING — only runs when executed directly
# ============================================================================
def main():
    from panda3d.core import load_prc_file_data

    # macOS GLSL compatibility: patch Ursina shaders from 130/140 to 120
    load_prc_file_data("", "notify-level-glgsg fatal")

    _VERT_120 = '''\
#version 120
uniform mat4 p3d_ModelViewProjectionMatrix;
attribute vec4 p3d_Vertex;
attribute vec2 p3d_MultiTexCoord0;
varying vec2 uvs;
uniform vec2 texture_scale;
uniform vec2 texture_offset;

void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uvs = (p3d_MultiTexCoord0 * texture_scale) + texture_offset;
}
'''

    _FRAG_120 = '''\
#version 120
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
varying vec2 uvs;

void main() {
    gl_FragColor = texture2D(p3d_Texture0, uvs) * p3d_ColorScale;
}
'''

    from ursina.shaders.unlit_shader import unlit_shader
    from ursina.shaders.unlit_with_fog_shader import unlit_with_fog_shader

    for _shdr in (unlit_shader, unlit_with_fog_shader):
        _shdr.vertex = _VERT_120
        _shdr.fragment = _FRAG_120
        _shdr.compiled = False

    from ursina import Ursina, Entity, Text, Sky, EditorCamera, camera, color

    # ========================================================================
    # APP
    # ========================================================================
    app = Ursina(
        title="Microgreens Greenhouse — Original Full Setup",
        borderless=False,
        size=(1400, 900),
    )

    # ========================================================================
    # DIMENSIONS
    # ========================================================================
    GH_W = 8.0
    GH_L = 30.0
    GH_WALL = 3.0
    GH_RIDGE = 4.0

    RACK_W  = 1.22
    RACK_D  = 3.66
    RACK_H  = 2.13
    TIERS   = 4
    TIER_SP = 0.46

    # ========================================================================
    # COLOUR PALETTE
    # ========================================================================
    C_STEEL    = (0, 0, 0.42)
    C_SHELF    = (120, 0.50, 0.38)
    C_MICRO    = (115, 0.65, 0.58)
    C_LED      = (285, 0.70, 1.0)
    C_WALL     = (160, 0.08, 0.94)
    C_ROOF     = (160, 0.05, 0.96)
    C_FLOOR    = (0, 0, 0.87)
    C_CONVEYOR = (42, 0.55, 0.68)

    C_ZONE_SEED  = (32, 0.28, 0.88)
    C_ZONE_GERM  = (275, 0.20, 0.82)
    C_ZONE_GROW  = (130, 0.14, 0.86)
    C_ZONE_HARV  = (0, 0.20, 0.88)
    C_ZONE_COLD  = (215, 0.25, 0.82)

    C_ORANGE  = (28, 0.75, 0.88)
    C_RED     = (0, 0.70, 0.82)
    C_BLUE    = (215, 0.60, 0.82)
    C_TEAL    = (180, 0.55, 0.68)
    C_DKBLUE  = (215, 0.70, 0.58)
    C_PURPLE  = (270, 0.45, 0.55)
    C_LTGRAY  = (0, 0, 0.75)
    C_DKGRAY  = (0, 0, 0.38)
    C_GREEN   = (140, 0.55, 0.55)

    # ========================================================================
    # HELPERS
    # ========================================================================
    def hsv(h, s, v, a=1.0):
        return color.hsv(h, s, v, a)

    def box(pos, scale, clr, a=1.0):
        return Entity(model="cube", position=pos, scale=scale, color=hsv(*clr, a))

    def labeled_box(label, pos, scale, clr, a=1.0, lscale=1.0):
        b = box(pos, scale, clr, a)
        if label:
            ly = scale[1] / 2 + 0.25
            Text(
                text=label, parent=b,
                position=(0, ly / scale[1] if scale[1] > 0.01 else 30, 0),
                scale=lscale * 16 / max(scale[0], scale[2], 0.4),
                billboard=True, origin=(0, 0), color=color.white,
            )
        return b

    def world_label(txt, pos, s=10, clr=(0, 0, 1)):
        anchor = Entity(position=pos)
        Text(text=txt, parent=anchor, scale=s, billboard=True, origin=(0, 0),
             color=hsv(*clr))

    # ========================================================================
    # GREENHOUSE STRUCTURE
    # ========================================================================
    Entity(model="plane", scale=(GH_W, 1, GH_L), color=hsv(*C_FLOOR), texture="white_cube")

    zones = [
        (C_ZONE_SEED,  -12.5, 5.0,  "SEEDING AREA"),
        (C_ZONE_GERM,  -8.5,  3.0,  "GERMINATION"),
        (C_ZONE_GROW,   0.0,  14.0, "GROWING ZONE"),
        (C_ZONE_HARV,   9.5,  5.0,  "HARVEST / WASH / PACK"),
        (C_ZONE_COLD,  13.5,  3.0,  "COLD STORAGE & UTILITY"),
    ]
    for zcol, zc, zlen, ztxt in zones:
        Entity(model="plane", scale=(GH_W - 0.3, 1, zlen), position=(0, 0.005, zc),
               color=hsv(*zcol))
        world_label(ztxt, (0, GH_WALL + 0.4, zc), s=14, clr=(0, 0, 0.25))

    wt = 0.08
    box((0, GH_WALL / 2, -GH_L / 2), (GH_W, GH_WALL, wt), C_WALL, 0.15)
    box((-GH_W / 2, GH_WALL / 2, 0), (wt, GH_WALL, GH_L), C_WALL, 0.15)
    box((GH_W / 2, GH_WALL / 2, 0), (wt, GH_WALL, GH_L), C_WALL, 0.15)
    box((-2.6, GH_WALL / 2, GH_L / 2), (2.8, GH_WALL, wt), C_WALL, 0.15)
    box((2.6, GH_WALL / 2, GH_L / 2), (2.8, GH_WALL, wt), C_WALL, 0.15)
    box((0, GH_WALL - 0.25, GH_L / 2), (2.4, 0.5, wt), C_WALL, 0.15)

    box((0, GH_RIDGE, 0), (GH_W + 0.2, 0.06, GH_L + 0.2), C_ROOF, 0.10)
    for z in range(-14, 15, 3):
        box((0, GH_RIDGE - 0.03, z), (GH_W, 0.06, 0.05), C_STEEL)

    # ========================================================================
    # VERTICAL GROW RACKS — 3 rows x 3 racks = 9 racks
    # ========================================================================
    ROW_X = [-2.5, 0.0, 2.5]
    COL_Z = [-5.0, -0.5, 4.0]

    def build_rack(cx, cz, name):
        hw, hd = RACK_W / 2 - 0.04, RACK_D / 2 - 0.04
        for dx in (-hw, hw):
            for dz in (-hd, hd):
                box((cx + dx, RACK_H / 2, cz + dz), (0.04, RACK_H, 0.04), C_STEEL)
        for dz in (-hd, hd):
            box((cx, RACK_H, cz + dz), (RACK_W - 0.08, 0.03, 0.03), C_STEEL)
        for dx in (-hw, hw):
            box((cx + dx, RACK_H, cz), (0.03, 0.03, RACK_D - 0.08), C_STEEL)
        for t in range(TIERS):
            sy = 0.30 + t * TIER_SP
            box((cx, sy, cz), (RACK_W - 0.10, 0.04, RACK_D - 0.10), C_SHELF)
            box((cx, sy + 0.035, cz), (RACK_W - 0.20, 0.02, RACK_D - 0.20), C_MICRO)
            led_y = sy + TIER_SP - 0.05
            for dz in (-RACK_D / 4, RACK_D / 4):
                box((cx, led_y, cz + dz), (1.15, 0.025, 0.04), C_LED)
        world_label(name, (cx, RACK_H + 0.35, cz), s=9, clr=(0, 0, 0.95))

    idx = 0
    for ri, rx in enumerate(ROW_X):
        for ci, rz in enumerate(COL_Z):
            idx += 1
            build_rack(rx, rz, f"Rack {chr(64 + idx)}")

    # ========================================================================
    # SEEDING AREA  (Z = -15 ... -10)
    # ========================================================================
    labeled_box("Seeding\nWorkbench",  (-1.5, 0.45, -13.0), (2.0, 0.90, 0.80), C_ORANGE)
    labeled_box("Seeder\nMachine",     (-1.5, 1.10, -13.0), (0.90, 0.40, 0.45), C_RED, lscale=0.55)
    labeled_box("Seed\nStorage",       (2.8, 1.00, -14.0),  (1.20, 2.00, 0.60), C_LTGRAY)
    labeled_box("Growing\nMedia Bins", (2.8, 0.40, -12.0),  (1.40, 0.80, 1.00), C_ORANGE, lscale=0.6)
    labeled_box("Seed Soak\nStation",  (-1.5, 0.45, -11.0), (1.20, 0.90, 0.80), C_BLUE)
    labeled_box("Prep\nTable",         (0.8, 0.45, -13.0),  (1.80, 0.90, 0.76), C_LTGRAY)

    # ========================================================================
    # GERMINATION / BLACKOUT ZONE  (Z = -10 ... -7)
    # ========================================================================
    for gx in ROW_X:
        box((gx, 0.92, -8.5), (1.22, 1.83, 0.46), C_PURPLE, 0.70)
        box((gx, 0.92, -8.5 + 0.24), (1.24, 1.85, 0.02), (270, 0.08, 0.14), 0.65)
        box((gx, 0.92, -8.5 - 0.24), (1.24, 1.85, 0.02), (270, 0.08, 0.14), 0.65)
    world_label("Blackout Racks", (0, 2.3, -8.5), s=9, clr=(270, 0.50, 0.90))
    labeled_box("Humidifier", (3.5, 0.23, -8.5), (0.35, 0.45, 0.35), C_TEAL, lscale=0.45)

    # ========================================================================
    # HARVEST / WASH / PACK  (Z = +7 ... +12)
    # ========================================================================
    labeled_box("Harvester\n(Mechanical)", (0.0, 0.60, 8.0),  (3.70, 1.20, 0.80), C_RED)
    labeled_box("Infeed\nConveyor",        (0.0, 0.45, 7.1),  (2.00, 0.10, 0.55), C_CONVEYOR, lscale=0.5)
    labeled_box("Bubble\nWash Tank",       (-2.0, 0.60, 9.8), (1.17, 1.20, 1.17), C_BLUE)
    labeled_box("Spin\nDryer",             (-0.2, 0.41, 9.8), (0.54, 0.82, 0.75), C_TEAL, lscale=0.5)
    labeled_box("Packaging\nTable",        (2.0, 0.45, 10.0), (1.83, 0.90, 0.76), C_LTGRAY)
    labeled_box("Scale",                   (2.0, 1.00, 10.0), (0.30, 0.12, 0.30), C_DKGRAY, lscale=0.35)
    labeled_box("Clamshell\nPackager",     (2.0, 0.45, 11.5), (1.50, 0.90, 1.00), C_BLUE, lscale=0.6)
    labeled_box("Tray\nWasher",           (-2.5, 0.28, 11.2), (1.12, 0.55, 0.51), C_TEAL, lscale=0.5)

    # ========================================================================
    # COLD STORAGE & UTILITY  (Z = +12 ... +15)
    # ========================================================================
    labeled_box("Walk-in\nCooler", (-2.0, 1.20, 13.5), (2.40, 2.40, 3.00), C_DKBLUE, a=0.55)
    box((-2.0, 1.0, 12.0), (0.85, 2.0, 0.06), C_DKGRAY)

    labeled_box("RO Water\nSystem", (2.5, 0.59, 14.0), (0.48, 1.17, 0.58), C_BLUE, lscale=0.45)
    box((3.7, 1.5, 14.0), (0.13, 0.13, 0.91), C_PURPLE)
    world_label("UV Sterilizer", (3.7, 2.0, 14.0), s=5, clr=(0, 0, 0.9))

    labeled_box("Tank A", (1.3, 0.71, 14.3), (0.60, 1.42, 0.60), C_GREEN, lscale=0.4)
    labeled_box("Tank B", (2.1, 0.71, 14.3), (0.60, 1.42, 0.60), C_GREEN, lscale=0.4)

    box((3.7, 1.0, 13.0), (0.60, 0.90, 0.15), C_GREEN)
    world_label("Dosing\nPumps", (3.7, 1.7, 13.0), s=5, clr=(0, 0, 0.9))

    box((3.7, 1.5, 12.2), (0.40, 0.50, 0.15), C_DKGRAY)
    world_label("Env\nController", (3.7, 2.1, 12.2), s=5, clr=(0, 0, 0.9))

    # ========================================================================
    # CLIMATE CONTROL
    # ========================================================================
    for hz in (-5, 5):
        box((-3.85, GH_WALL - 0.4, hz), (0.90, 0.30, 0.30), (0, 0, 0.88))
        world_label("HVAC", (-3.85, GH_WALL + 0.1, hz), s=5, clr=(0, 0, 0.9))
    for hz in (-5, 5):
        labeled_box("Condenser", (-4.8, 0.28, hz), (0.80, 0.55, 0.55), C_DKGRAY, lscale=0.4)

    labeled_box("Dehumidifier", (3.5, 0.30, 0.0), (0.92, 0.60, 0.62), C_BLUE, lscale=0.5)

    for fz in range(-12, 14, 5):
        for fx in (-2, 2):
            box((fx, GH_WALL - 0.15, fz), (0.45, 0.06, 0.45), C_DKGRAY)
    world_label("HAF Fans (x12)", (2, GH_WALL + 0.25, -12), s=5, clr=(0, 0, 0.65))

    for ex in (-2, 2):
        box((ex, GH_WALL - 0.8, -14.9), (0.80, 0.80, 0.12), C_DKGRAY)
    world_label("Exhaust Fans", (0, GH_WALL - 0.0, -14.9), s=7, clr=(0, 0, 0.95))

    box((0, GH_WALL - 0.5, -2.0), (0.46, 0.51, 0.46), C_RED)
    world_label("CO2\nGenerator", (0, GH_WALL + 0.2, -2.0), s=6, clr=(0, 0, 0.95))

    # ========================================================================
    # CONVEYORS & TRANSPORT
    # ========================================================================
    for cz in range(-13, 8):
        box((0, 0.03, cz + 0.5), (0.55, 0.05, 1.02), C_CONVEYOR)
    for rz in COL_Z:
        for rx in (-2.5, 2.5):
            length = abs(rx) - 0.35
            cx = rx / 2.0
            box((cx, 0.03, rz), (length, 0.05, 0.50), C_CONVEYOR, 0.8)
    world_label("Main Conveyor", (0, 0.5, -3), s=6, clr=(42, 0.6, 0.9))
    labeled_box("Rolling\nCart", (0, 0.85, -3.5), (0.56, 1.70, 0.71), C_CONVEYOR, lscale=0.45)

    # ========================================================================
    # ENVIRONMENTAL SENSORS
    # ========================================================================
    for sp in [(-3.8, 1.5, -4), (-3.8, 1.5, 3), (3.8, 1.5, -1)]:
        box(sp, (0.15, 0.12, 0.08), C_GREEN)
    world_label("Sensor", (-3.8, 1.85, -4), s=4, clr=(120, 0.6, 0.85))

    # ========================================================================
    # SKY + CAMERA + HUD
    # ========================================================================
    Sky(color=color.hsv(210, 0.15, 0.92))

    ec = EditorCamera()
    ec.rotation = (25, -40, 0)
    camera.z = -35

    Text(
        text=(
            "MICROGREENS GREENHOUSE  |  Original Full Setup\n"
            "8m x 30m  |  9 CropKing-style Racks  |  4 Tiers Each\n"
            "------------------------------------------------------\n"
            "Controls:\n"
            "  Right-click + drag  =  Orbit / Rotate\n"
            "  Middle-click + drag =  Pan\n"
            "  Scroll wheel        =  Zoom\n"
            "------------------------------------------------------\n"
            "Zones (colour-coded floor):\n"
            "  Orange   Seeding Area\n"
            "  Purple   Germination (Blackout)\n"
            "  Green    Growing Zone\n"
            "  Red      Harvest / Wash / Pack\n"
            "  Blue     Cold Storage & Utility"
        ),
        position=(-0.87, 0.48),
        scale=0.65,
        color=color.hsv(0, 0, 0.96),
        background=True,
        background_color=color.hsv(0, 0, 0.08, 0.72),
    )

    app.run()


if __name__ == "__main__":
    main()
