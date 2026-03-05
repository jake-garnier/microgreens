# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Single-file Python project (`greenhouse_3d.py`) that renders an interactive 3D commercial microgreens greenhouse designed for Japan operations using the Ursina game engine on top of Panda3D.

## Commands

```bash
# Setup
python3 -m venv .venv && source .venv/bin/activate
pip install ursina

# Run (opens interactive 3D window)
python greenhouse_3d.py
```

No test suite, linter, or build system is configured.

## Architecture

Everything lives in `greenhouse_3d.py` (~370 lines), organized top-to-bottom:

1. **Panda3D/Ursina init** — `from ursina import *`, app created with `Ursina()`
2. **Constants** — Greenhouse dimensions (8m×30m×4m), rack specs (CropKing-style 4-tier), all prefixed `GH_`, `RACK_`, `TIER_`
3. **Color palette** — HSV tuples as module-level constants: `C_ZONE_*` for floor tints, `C_STEEL`/`C_SHELF`/etc. for materials
4. **Helpers** — `hsv()` wraps `color.hsv()`, `box()`/`labeled_box()` are entity factories, `world_label()` creates billboard text
5. **Scene assembly** — Zones laid out along Z axis: structure → grow racks (Z -5 to +4) → seeding (Z -15 to -10) → germination (Z -10 to -7) → harvest/wash/pack (Z +7 to +12) → cold storage/utility (Z +12 to +15) → climate control → conveyors → sensors
6. **Rendering** — `DirectionalLight` + `AmbientLight`, `Sky`, `EditorCamera` (orbit/pan/zoom), HUD legend via `Text`

Key patterns:
- All 3D objects are positioned in meters using Cartesian space (X=width, Y=height, Z=length)
- Colors are HSV tuples passed through the `hsv()` helper; add new colors as `C_` constants
- `labeled_box()` creates a cube `Entity` with auto-facing billboard `Text` above it
- `build_rack()` is the only compound builder function — assembles uprights, shelves, LEDs for one rack
- Python 3.14 virtual environment in `.venv/`
