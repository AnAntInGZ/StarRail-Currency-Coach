# StarRail Currency Coach

[简体中文](README.md) | **English**

A desktop companion for Honkai: Star Rail's Currency Wars. Reads the game screen and offers shop, deployment, equipment and positioning suggestions in a desktop client and floating window.

![Client demo](docs/assets/client.png)

## Features

- Live dashboard with shop offers, gold, HP, capacity, deployed units and bench.
- Team recommendations for early, middle and final stages, including purchases, swaps, positioning and equipment.
- Win-oriented route matching and collection-oriented prioritization of visible new-collection markers.
- Strategy library with target stars, equipment, author attribution, source links and online updates.
- Session history of up to 200 stable observations, exportable as JSON.
- Local RapidOCR and image matching, screenshot analysis and offline demo.

## Getting started

Live capture requires Windows 10 version 2004 or later, the Chinese mainland game client in Simplified Chinese, windowed mode and a **1920×1080 game client area**. The companion UI is in Simplified Chinese.

1. Open the [latest release](https://github.com/AnAntInGZ/StarRail-Currency-Coach/releases/latest) and download the `Windows-x64-Setup.exe` installer.
2. Install and launch the client. Python is included. For portable use, download and extract `Portable.zip`.
3. Download character and equipment recognition assets in Settings.
4. Click **开始陪玩**, return to the game and optionally enable the floating window.

Click **离线演示** to explore the client without a game session. macOS supports screenshot analysis and the offline demo.

Run from source with Python 3.11:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m currency_assistant
```

## Strategies and decisions

The bundled library contains three routes for **4.7 / S2**. Use the sync button in Settings to update the library; updates take effect immediately.

The planner selects a stage by capacity and ranks routes using owned characters, stars and shop offers. Dynamic programming selects a lineup with up to four front-line and six back-line characters, accounting for stage targets and repositioning. Each observation produces one primary purchase and alternatives. Equipment suggestions use inventory, equipment slots and crafting materials.

Recognition runs locally. Initial model and icon downloads and library updates use the network. Session observations stay in memory until exported. Assets and routes are cached in `%LOCALAPPDATA%\StarRailCurrencyCoach` on Windows and `~/.local/share/StarRailCurrencyCoach` elsewhere.

## CLI

```powershell
.venv\Scripts\python.exe -m currency_assistant --image shop.png --output result.json
.venv\Scripts\python.exe -m currency_assistant --demo --mode collect
.venv\Scripts\python.exe -m currency_assistant --sync
.venv\Scripts\python.exe -m currency_assistant --download-assets
```

Use `--game-version 4.7` to check a specific game version against the library.

## Development and packaging

```powershell
.venv\Scripts\python.exe tools/check_client.py
.venv\Scripts\python.exe tools/smoke_ocr.py
```

Run `build_windows.bat` to build the Windows client. Pushing a version tag such as `v0.1.1` runs checks and publishes a GitHub Release with a Windows installer, portable archive and SHA256 checksums.

Current development focuses on portrait, equipment and collection-marker recognition, plus Windows gameplay validation. Decisions use route-matching scores; battle simulation, reroll and leveling plans are not implemented yet. Bonds are displayed as character counts. See [development notes](docs/client.md) for implementation and test records.

## Stack and attribution

[RapidOCR](https://github.com/RapidAI/RapidOCR) 3.10.1, PP-OCRv4 detection, PP-OCRv5 mobile recognition, ONNX Runtime CPU, OpenCV, PySide6 and MSS.

Layout and recognition research references [March7thAssistant](https://github.com/moesnow/March7thAssistant). Read-only API research references [hsr_currency_war_transfer](https://github.com/NullOkami47/hsr_currency_war_transfer). Source code is licensed under [GPL-3.0](LICENSE); see [THIRD_PARTY.md](THIRD_PARTY.md) for dependencies and data attribution.
