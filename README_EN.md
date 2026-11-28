[فارسی](README_FA.md) | [English](README_EN.md)

# HE Shell & Tube Generator

**An educational AI agent for preliminary shell-and-tube heat exchanger sizing.**

[فارسی](README.md) · [Complete Persian roadmap](docs/ROADMAP_FA.md) · [Architecture](docs/ARCHITECTURE.md) · [Installation](docs/INSTALLATION.md) · [Customization](docs/CUSTOMIZATION.md)

Learn how to connect natural-language requests, explicit engineering inputs, deterministic Python tools and a complete chat interface. Backend modules are intentionally shortened for teaching. The existing interface, styles, animations, math rendering, scroll behavior, image-generation implementation and SVG drawing function are preserved in full.

## Features

- Persian/English chat, RTL support, light/dark themes, conversation sidebar, thinking animation and typed replies.
- Water/water thermal duty, energy balance, counterflow LMTD, 1–2 correction factor and area sizing.
- Trial tube count, effective length, simple square packing and enclosing shell diameter.
- Markdown report, JSON results and SVG drawing; optional model-generated presentation image.
- Offline demo, optional local OpenAI-compatible dialogue and cloud-assisted live extraction.
- Per-conversation numerical memory, recent messages, a single FIFO worker and Desktop setup.

## Quick start

Requires Python 3.12+ and Git. Installing dependencies needs internet access. The installed demo does not need API keys or a running model.

```powershell
git clone https://github.com/FANTOM-afk/he-shell-and-tube-generator.git
cd he-shell-and-tube-generator
python setup_desktop.py --install --launch
```

On Windows, `py -3` can replace `python`. The setup script creates a fresh `HE_Shell_and_Tube_Generator` folder on the actual Desktop, verifies the payload, installs requirements and starts the UI. It preserves existing folders by using an incremented suffix.

Open [localhost:8501](http://127.0.0.1:8501) and send `/demo`, or paste the complete [example JSON](educational_agent/examples/water_case.json). Run `python setup_desktop.py` without flags to copy and open files only. See the [installation guide](docs/INSTALLATION.md) for direct execution, macOS/Linux and individual setup options.

## Modes

| Mode | Behavior |
|---|---|
| `demo` — default | Fixed `/demo` case or explicit JSON; no free-text extraction and no model calls |
| `live` | Cloud classification and constrained extraction; local/cloud dialogue; requires personal configuration |

The installer creates `.env` from an empty-key template. Enable live mode and configure your own providers there. See [live model setup](docs/INSTALLATION.md#live-models). Optional image generation also needs a compatible image model and vision-capable validation model.

## Repository map

| Path | Purpose |
|---|---|
| [educational_agent](educational_agent) | Standalone teaching application and full graphics |
| [docs/ROADMAP_FA.md](docs/ROADMAP_FA.md) | Detailed Persian build roadmap and customization map |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Request flow and every component's responsibility |
| [docs/CUSTOMIZATION.md](docs/CUSTOMIZATION.md) | Configuration, UI/backend contract and extension points |
| [setup_desktop.py](setup_desktop.py) | Verify, copy, optionally install and launch |
| [refresh_manifest.py](refresh_manifest.py) | Refresh the explicit distributable after editing |
| [tests](tests) | Offline behavioral checks |
| [.github/workflows](.github/workflows) | GitHub Actions configuration for Python 3.12/3.13 checks |

## Supported teaching case

Liquid water between 0 and 100 °C, constant properties, SI input and one shell pass/two tube passes. All example fields are required. The solver checks energy balance and requires F > 0.85 by default.

Reference output: heat duty **6.688 MW**, LMTD **24.663 K**, F **0.942046** and area **287.8575 m²**.

This is preliminary educational sizing. Pressure drop, boiling, material selection, fouling calculations, mechanical design and code compliance are outside this edition. Backend features such as protected translation, full evidence validation, generated summaries and isolated process cancellation are deliberately simplified. Numerical calculations are performed by Python tools, not by the language model.

## Checks and changes

From the repository root, with requirements installed in the active Python environment:

```powershell
python -m unittest discover -s tests -v
```

After editing runtime files, run `python refresh_manifest.py`. Add a new runtime file explicitly with `--add he_agent/new_tool.py`. Git checkout line-ending differences are accounted for in text-file hashes. Local secrets, conversations, outputs and virtual environments are excluded.

Offline behavior and full-interface rendering have been checked in the project environment. Live provider calls, actual generated images and a fresh internet dependency install were not part of those offline checks. Hosted CI results are available after publication.

## License

This project is licensed under the [MIT License](LICENSE).
Copyright (c) 2026 FANTOM-afk.

---

Made with ❤️ by FANTOM-afk
