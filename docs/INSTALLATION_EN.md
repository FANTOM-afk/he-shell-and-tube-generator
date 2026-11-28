[فارسی](INSTALLATION_FA.md) | [English](INSTALLATION_EN.md)

# Installation

## Requirements

- Python 3.12 or newer; this edition has been checked in the project's Python 3.13 environment.
- Git to clone the repository, or a downloaded repository archive.
- Internet access to install Python packages. The installed offline demo makes no model requests.

## Desktop setup

After cloning, open a terminal in the repository root:

```powershell
python setup_desktop.py --install --launch
```

On Windows, `py -3` may be used instead of `python`. The installer checks the payload, creates a new `HE_Shell_and_Tube_Generator` folder on the actual Desktop, copies the runtime and guide, creates a local `.env` with empty keys, installs dependencies into `.venv` and runs the interface. Existing folders are preserved by choosing an incremented suffix.

| Option | Behavior |
|---|---|
| No options | Copy files and open their folder; do not install or launch |
| `--install` | Create `.venv` and install requirements |
| `--launch` | Prepare dependencies and launch Streamlit |
| `--repo URL` | Clone the specified HTTPS/SSH repository into a temporary directory before copying |
| `--ref NAME` | Select a branch/tag with `--repo` |
| `--desktop PATH` | Override the destination parent directory |
| `--no-open` | Do not open a file-manager window |

`SETUP_DESKTOP.bat` is the Windows double-click entry point. It copies and opens files by default. Run the command above when you also want dependencies installed and the app launched.

After installation, `run.bat` launches the app on Windows. On macOS/Linux, run `.venv/bin/python server.py` inside the installed folder.

## Run inside the repository

Windows:

```powershell
cd educational_agent
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe server.py
```

macOS/Linux:

```bash
cd educational_agent
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python server.py
```

Open [localhost:8501](http://127.0.0.1:8501). Send `/demo`, or paste the complete JSON from `examples/water_case.json`. Free text is not parsed in default demo mode. The numerical examples, report and SVG work without model credentials.

Terminal interface: run `main.py` with the same virtual-environment Python. Commands: `/demo`, `/clear`, `/exit`.

## Live models

Edit the installed project's `.env`:

```dotenv
AGENT_MODE=live
AGENT_BASE_URL=http://127.0.0.1:11434/v1
AGENT_MODEL=qwen2.5:14b
GAPGPT_BASE_URL=https://api.gapgpt.ir/v1
GAPGPT_API_KEY=YOUR_OWN_KEY
GAPGPT_FALLBACK_MODEL=YOUR_AVAILABLE_CHAT_MODEL
GAPGPT_IMAGE_ENABLED=false
```

The local model endpoint must be running if selected. Cloud routing/extraction needs the cloud configuration even when dialogue is local. Model names in the example are editable configuration, not a guarantee of provider availability. The full-cloud toggle sends dialogue and saved-result explanation to the cloud too.

Enable optional presentation images with `GAPGPT_IMAGE_ENABLED=true` and a compatible image model. Visual verification also needs a vision-capable chat model. SVG drawing is independent of model image generation.

## Troubleshooting

| Symptom | Check |
|---|---|
| Syntax error on launch | Confirm Python is at least 3.12 |
| Missing module | Install requirements with the same `.venv` Python used to launch |
| Port 8501 occupied | Stop the other app, or launch `python -m streamlit run ui.py --server.port=8502` |
| Example button only shows instructions | Send `/demo`; free-text starter questions require live mode |
| Input rejected | Supply all nine fields with the exact units in the example |
| F or energy-balance failure | Review temperatures, flows and supported 1–2 arrangement |
| Live mode fails | Check local endpoint, cloud key, compatible model and timeouts |
| Image fails but calculation succeeds | Check image endpoint/model, reference and vision model; saved numerical results remain available |
| Manifest mismatch after editing | Run `python refresh_manifest.py` in the repository root |

## Verification

From the repository root, using the Python environment containing the requirements:

```powershell
python -m unittest discover -s tests -v
```

Local verification covers the offline solver, invalid inputs, drawing, manifests, safe Desktop copying, queue, chat persistence and full-interface rendering. Hosted CI runs the included offline tests; its status should be checked after publishing. No API calls, image-generation charges or real model credentials are required for those tests.
