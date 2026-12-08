# StarRail Currency Coach

[简体中文](README.md) | **English**

A local desktop companion for Honkai: Star Rail's Currency Wars. It observes the game through OCR and image matching, then displays team, shop, deployment, equipment and positioning suggestions in a desktop client and an optional floating window. You perform every game action yourself.

> **Alpha:** the client and decision pipeline are implemented, but Windows gameplay recognition accuracy and strategy performance have not been validated. The three bundled routes are experimental and require explicit opt-in. Unknown observations remain unknown; heuristic scores are not win probabilities.

![Offline client demo](docs/assets/client.png)

## Features

- Live dashboard: shop offers, gold, HP, capacity, observed units, bench and suggested deployment.
- Rule-based decisions: staged route comparison, one primary purchase with mutually exclusive alternatives, deployment, positioning, conditional sales and equipment crafting.
- Win-oriented and collection-oriented modes. Collection mode only prioritizes explicitly visible uncollected markers; it does not know account history.
- Strategy library with early/mid/final stages, target stars, author attribution and source links.
- Session history: up to 200 stable observations in memory, with explicit JSON export.
- Background candidate-data synchronization and icon downloads; local inference during gameplay.
- Screenshot analysis, clearly labeled offline demo, OCR inspection and floating suggestions.

## Windows setup

1. Install **64-bit Python 3.11**, including the Python Launcher.
2. Download or clone the repository and double-click `start.bat`. Dependencies install on first launch; missing OCR models download on first analysis.
3. Use the **Chinese mainland PC client, Simplified Chinese UI, windowed mode and a 1920×1080 client area**.
4. In Settings, download character/equipment recognition assets, confirm the game version, and opt into experimental strategies if using bundled routes.
5. Start the companion, return to the game and optionally enable the floating window.

Windows 10 version 2004 or later is required for live capture. macOS supports the desktop UI, screenshot analysis and demo, but not live game capture. This English README does **not** imply English game-interface support; the application UI currently uses Simplified Chinese.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m currency_assistant
```

Click **离线演示** (Offline demo) to try the full interface without running the game.

## Decision boundaries

The planner selects a stage by capacity, compares routes against owned units and offers, then uses dynamic programming to select and assign owned characters. It limits deployment to four front-line and six back-line characters and scores stage relevance, star levels and fewer moves. It does not simulate battles.

Purchases require confirmed identity, price, gold, owned-unit stars and bench space. At most one primary purchase is suggested per observation. Sales require a full bench, a one-star reserve unit with confirmed empty equipment, and no use in any stage of the selected route. Equipment and crafting suggestions require confirmed slots and materials.

Missing information pauses dependent decisions. The planner does not assume one star, empty equipment or completed collection status. Visible bond counts are not presented as verified activation tiers.

## CLI

```powershell
.venv\Scripts\python.exe -m currency_assistant --image shop.png --game-version 4.7 --experimental --output result.json
.venv\Scripts\python.exe -m currency_assistant --demo --mode collect --game-version 4.7 --experimental
.venv\Scripts\python.exe -m currency_assistant --sync
.venv\Scripts\python.exe -m currency_assistant --download-assets
```

## Data and privacy

Bundled data was retrieved on December 8, 2026 and is labeled **4.7 / S2**. Check the actual game version. Candidate data and icons are cached under `%LOCALAPPDATA%\StarRailCurrencyCoach` on Windows and `~/.local/share/StarRailCurrencyCoach` elsewhere. Observations stay in memory unless explicitly exported. Gameplay analysis does not use remote OCR or an LLM API.

Syncing a route does not verify its effectiveness. New data is never automatically marked as validated.

## Verification and packaging

```powershell
.venv\Scripts\python.exe tools/check_client.py
.venv\Scripts\python.exe tools/smoke_ocr.py
```

Checks cover actual OCR on a synthetic image, financial/bench/version gates, goal-dependent purchases, deployment constraints and offscreen UI behavior. They are not a substitute for Windows gameplay validation.

Run `build_windows.bat` to package with PyInstaller. The Windows GitHub Actions workflow also checks and builds the client; after a successful run, download its artifact. A workflow definition alone is not evidence of a successful build.

## Limitations

Portrait cropping, animation, special units and dynamic layouts can prevent reliable identification. Star icons, equipment ownership and collection markers need more real-world validation. A shop may reuse a confirmed board snapshot for at most five seconds while gold remains unchanged; otherwise dependent decisions pause. Not every lineup or special mechanic is supported. Refresh/level-up recommendations are withheld when required economic data is missing. The 1–2 second update target is not a guarantee.

## Stack and attribution

[RapidOCR](https://github.com/RapidAI/RapidOCR) 3.10.1, PP-OCRv4 detection, PP-OCRv5 mobile recognition, ONNX Runtime CPU, OpenCV, PySide6 and MSS.

Layout and recognition research references [March7thAssistant](https://github.com/moesnow/March7thAssistant). Read-only API research references [hsr_currency_war_transfer](https://github.com/NullOkami47/hsr_currency_war_transfer). Source code is licensed under [GPL-3.0](LICENSE); see [THIRD_PARTY.md](THIRD_PARTY.md) for dependencies and data attribution.
