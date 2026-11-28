[فارسی](ROADMAP_FA.md) | [English](ROADMAP_EN.md)

<div dir="ltr">

# Guide to building the shell-and-tube heat exchanger agent

This folder is the educational edition of our project. Internal architecture and code are simplified to expose how an agent is built; the complete UI, styles, animations, scrolling, Markdown and math display, image generation and SVG drawing function are retained.

The edition is standalone and requires no files outside this folder. Creating it did not change the production project files.

## Goal and workflow

The user describes a problem; the agent identifies the request, extracts and checks data, calls Python tools and explains the result. The user can then ask about that result. The language model manages conversation; Python performs numerical calculations.

| Mode | Educational behavior | Requirements |
|---|---|---|
| `demo`, default | `/demo` solves a fixed explicit example; user JSON is also supported; no free-text extraction | Python and installed dependencies; no model or API key |
| `live` | Cloud classification and extraction; dialogue through local or cloud model | Model, endpoint and personal key configured in `.env` |

Even in `live`, validation is educational and limited. Calculations support only liquid water between 0 and 100 °C, specified SI units, one shell pass and two tube passes. Every example field is required. The full project has more evidence checks, translation, recovery and tools.

## Getting the repository and creating Desktop files

Install **Python 3.12 or newer** and Git. The full UI uses Python 3.12 syntax. The edition was checked in the project's Python 3.13 environment.

After repository publication, obtain it with:

```powershell
git clone https://github.com/FANTOM-afk/he-shell-and-tube-generator.git
cd he-shell-and-tube-generator
python setup_desktop.py --install
```

On Windows, `py -3` can replace `python`.

The script:

1. Checks files against the list and SHA-256 hashes in [project_manifest.json](../educational_agent/project_manifest.json).
2. Finds the actual Desktop, including a Desktop relocated to OneDrive on Windows.
3. Creates `HE_Shell_and_Tube_Generator`, choosing a numbered suffix if it exists; no existing files are overwritten.
4. Copies only listed educational files; original project keys, personal conversations and virtual environment are excluded.
5. Creates `.env` from [.env.example](../educational_agent/.env.example), with empty keys and demo mode.
6. With `--install`, creates the environment and installs dependencies; internet is required.
7. Opens the prepared folder in the file manager.

To prepare and launch together:

```powershell
python setup_desktop.py --install --launch
```

To copy and open without installation:

```powershell
python setup_desktop.py
```

`SETUP_DESKTOP.bat` performs this by double-click on Windows. Installation is optional for copying, but dependencies must be installed to run.

If you have the script separately and want it to obtain the rest from Git:

```powershell
python setup_desktop.py --repo https://github.com/FANTOM-afk/he-shell-and-tube-generator.git --install --launch
```

`--repo` accepts HTTPS or SSH; the repository must contain `educational_agent/project_manifest.json`. `--ref BRANCH_OR_TAG` selects a branch/tag. `--desktop "C:\some\folder"` changes the destination, and `--no-open` suppresses the file-manager window.

## Running the educational edition directly

Inside `educational_agent`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe server.py
```

Interface: [http://127.0.0.1:8501](http://127.0.0.1:8501). By default, the application is accessible only on your computer.

After Desktop installation, [run.bat](../educational_agent/run.bat) launches it. On macOS/Linux, the virtual-environment Python is `.venv/bin/python`; the installer handles this distinction. Terminal interface:

```powershell
.\.venv\Scripts\python.exe main.py
```

Send `/demo` in chat. Starter buttons retain the production project's natural-language examples; in `demo`, they display instructions rather than extract text. For custom input, edit [examples/water_case.json](../educational_agent/examples/water_case.json) and send the complete JSON.

## File structure

| Path | Contents |
|---|---|
| `docs/ROADMAP_FA.md` | Complete Persian guide, corresponding to this document |
| `setup_desktop.py` | Optional Git retrieval, verification, copying and installation |
| `SETUP_DESKTOP.bat` | Simple Windows Desktop-script entry |
| `refresh_manifest.py` | Refresh installation list after educational edits |
| `educational_agent/` | Standalone educational project root |
| `educational_agent/he_agent/` | Intake, dialogue, computation, memory and graphics modules |
| `educational_agent/config/` | Agent behavior and example assumptions |
| `educational_agent/assets/` | Complete CSS and current logo |
| `educational_agent/.streamlit/` | Base Streamlit configuration |
| `educational_agent/examples/` | Example data with explicit units |
| `educational_agent/output/` | Local runtime outputs; created at execution and Git-ignored |

## Request path

```mermaid
flowchart TD
    A["User message"] --> B["Request classification"]
    B --> C["Dialogue or explanation"]
    B --> D["Problem data"]
    D --> E["Input and evidence checks"]
    E --> F["Python tools"]
    F --> G["Report and drawing"]
    C --> H["UI response"]
    G --> H
```

## Stage 1 — Runtime and model connection

| File | Function | Customization |
|---|---|---|
| [requirements.txt](../educational_agent/requirements.txt) | Model SDK, HTTP, dotenv, Streamlit, Pillow and Windows timezone dependencies | Library versions; verify UI and model connection after changes |
| [.env.example](../educational_agent/.env.example) | Configuration template without real keys | Model, endpoint, timeout, `demo/live`, imaging |
| [.gitignore](../educational_agent/.gitignore) | Exclude `.env`, environment, caches and outputs | New cache/output paths |
| [app.py](../educational_agent/app.py) | Coordinate input, routing, extraction, tools, reports and conversation | Stage order, local model, cloud conditions and new tools |
| [main.py](../educational_agent/main.py) | Terminal loop with `/clear`, `/exit` and session memory | Commands, language and input method |
| [he_agent/__init__.py](../educational_agent/he_agent/__init__.py) | Declare Python package | Public module exports if needed |

For real models, set `AGENT_MODE=live` and your own `GAPGPT_API_KEY` in `.env`. `GAPGPT_FALLBACK_MODEL` selects the cloud model. Example model names are editable; access depends on your service.

The local model uses `AGENT_BASE_URL`, for example Ollama at `http://127.0.0.1:11434/v1`. A local failure falls back to cloud. “All work with the cloud model” also moves dialogue and explanation to cloud; it makes no service calls in `demo` mode.

## Stage 2 — Agent identity and behavior

[config/AGENT_PROFILE.md](../educational_agent/config/AGENT_PROFILE.md) defines tone, language, explanation depth, missing-data behavior and tool use. Customize friendly/formal style, examples and formula explanations.

Changing its name alone does not rename the UI: brand text is in [ui.py](../educational_agent/ui.py) and the logo in [assets/calendula.jpg](../educational_agent/assets/calendula.jpg). Restart after editing the profile.

## Stage 3 — Classification and extraction

| File | Role in the example | Possible extension |
|---|---|---|
| [he_agent/message_routing.py](../educational_agent/he_agent/message_routing.py) | Simple JSON, `/demo`, explanation and chat routing; cloud free-text classification in live mode | Case editing, design comparison, drawing |
| [he_agent/tools.py](../educational_agent/he_agent/tools.py) | `ProblemIntakeTool` contract, required fields, finite numbers, temperatures, units and constrained cloud extraction | Fields, fluids, pressure, unit conversion, incomplete data |
| [he_agent/source_evidence.py](../educational_agent/he_agent/source_evidence.py) | Literal quotation and numeric-token matching | Number boundaries, unit semantics, hot/cold assignment, sentences, conflicts |
| [he_agent/persian_intake.py](../educational_agent/he_agent/persian_intake.py) | Attach evidence checking while retaining original text | Production protected translation and multistage checks |
| [he_agent/translation_provider.py](../educational_agent/he_agent/translation_provider.py) | Example explanation translation; unused for numeric intake | Language, translation model and result checks |

The production version has more extensive translation, unit and stream-assignment checks. Here the model reads Persian directly and limited literal evidence is checked. A number appearing in a quote alone does not prove correct stream assignment.

Input contract:

```json
{
  "hot_mass_flow_kg_s": 80,
  "hot_inlet_C": 60,
  "hot_outlet_C": 40,
  "cold_mass_flow_kg_s": 160,
  "cold_inlet_C": 20,
  "cold_outlet_C": 30,
  "U_dirty_W_m2K": 1000,
  "shell_passes": 1,
  "tube_passes": 2
}
```

Field names specify units. This example performs no unit conversion; kg/h or K requires valid conversion support. Geometry comes from settings assumptions; flows and temperatures come from input.

## Stage 4 — Calculations and preliminary design

| File | Function | Where to change |
|---|---|---|
| [solvers.py](../educational_agent/solvers.py) | Validate, load assumptions, invoke thermal and geometry tools, aggregate results | Order, tools, result structure, final checks |
| [he_agent/calculation_tools.py](../educational_agent/he_agent/calculation_tools.py) | Allowed-tool example and registered operations | Tool definitions and eligibility; stepwise cloud selection is absent |
| [he_agent/thermal_sizing.py](../educational_agent/he_agent/thermal_sizing.py) | Both duties, balance, LMTD, 1–2 F and area | Temperature-dependent properties, other arrangements, acceptance limits |
| [he_agent/preliminary_design.py](../educational_agent/he_agent/preliminary_design.py) | Tube count, effective length, simple square layout, enclosing shell diameter, estimated velocity; full SVG function at end | Geometry in `build_geometry`, drawing in `save_schematic` |
| [config/design_defaults.json](../educational_agent/config/design_defaults.json) | Constant cp/density, F limit, balance tolerance, dimensions | Diameter, thickness, length, pitch, tubesheet and baffle distances; values must remain physical |
| [examples/water_case.json](../educational_agent/examples/water_case.json) | Fixed `/demo` case | Default problem; send personal inputs separately in chat |

Main equations:

$$Q_h=\dot m_h c_p(T_{h,in}-T_{h,out})$$

$$Q_c=\dot m_c c_p(T_{c,out}-T_{c,in})$$

$$\Delta T_{lm}=\frac{\Delta T_1-\Delta T_2}{\ln(\Delta T_1/\Delta T_2)}$$

$$A=\frac{Q}{U_d F\Delta T_{lm}}$$

Equal terminal differences give LMTD equal to that difference. The example enforces `F > 0.85`. Within balance tolerance, the mean duty sizes the area, and imbalance is saved.

Complete pressure, pressure-drop, boiling, material, standards and mechanical checks are absent. Tube velocity is not hydraulic approval. Square layout was chosen to teach the architecture; production geometry search is more extensive.

## Stage 5 — Memory and execution

| File | Role | Possible extension |
|---|---|---|
| [server.py](../educational_agent/server.py) | UI contract, JSON storage, chat management/export, single-worker queue and run files | SQLite, recovery, process isolation |
| [he_agent/agent_worker.py](../educational_agent/he_agent/agent_worker.py) | Connect queue to `ask_agent`; runs in a thread | Separate process, stage/results over a pipe |
| [he_agent/runtime_services.py](../educational_agent/he_agent/runtime_services.py) | Shared service per data folder in Streamlit process | Service lifetime or external queue |
| [he_agent/conversation_memory.py](../educational_agent/he_agent/conversation_memory.py) | Last exact result in the same chat | Multiple designs and referenced-result selection |
| [he_agent/sumruzer.py](../educational_agent/he_agent/sumruzer.py) | Last eight completed messages; no model summary | Per-chat rolling cloud summary |
| [he_agent/cloud_fallback.py](../educational_agent/he_agent/cloud_fallback.py) | Small OpenAI-compatible cloud connection | Provider, model, timeout, JSON, tools |
| [he_agent/retry_policy.py](../educational_agent/he_agent/retry_policy.py) | Bounded transient-error retries | Count and delay; do not retry invalid input/access failures |

`output/chats/chats.json` is a simple single-process store; do not run two applications against one data directory. Production uses SQLite and a separate worker.

Cancellation is cooperative: the reply is cancelled and later stages stop at checkpoints; an in-progress network call may continue in the background until timeout. This differs from terminating an independent worker.

Numerical memory is separate from text history; earlier case numbers are not injected into new extraction. In `demo`, explanation requests redisplay the saved report; flexible language rewriting requires `live`.

## Stage 6 — Complete graphics

These files were copied in full from the current project:

| File | Existing capabilities | Customization |
|---|---|---|
| [ui.py](../educational_agent/ui.py) | Chat, sidebar, management, language, theme, cloud option, thinking animation, typed reply, stop, downloads | Text: `COPY`; starters: `STARTERS`; animation: `THINKING_LINES`/`thinking_markup`; page: `main` |
| [assets/workspace.css](../educational_agent/assets/workspace.css) | Colors, spacing, RTL/LTR, mobile, header, sidebar, animations | Variables, sizing, selectors, keyframes; match UI container names |
| [assets/calendula.jpg](../educational_agent/assets/calendula.jpg) | Current logo | Replace image at same name or edit `LOGO` |
| [he_agent/chat_rendering.py](../educational_agent/he_agent/chat_rendering.py) | Code-safe Markdown/LaTeX preparation, reply chunks | Formula/code rules; check tables and multiline math |
| [he_agent/chat_navigation.py](../educational_agent/he_agent/chat_navigation.py) | End scrolling and user interruption | Follow duration and DOM selectors |
| [.streamlit/config.toml](../educational_agent/.streamlit/config.toml) | Base theme, loopback, disabled usage statistics | Colors and server configuration |
| [image_gen.py](../educational_agent/image_gen.py) | Reference-based generation, data prompt, download/file validation | Model, `_build_prompt`, image parameters |
| [he_agent/image_workflow.py](../educational_agent/he_agent/image_workflow.py) | Reference, generation, model visual review, status | `save_reference_image` colors and `validate_result_image` rules |
| `he_agent/preliminary_design.py::save_schematic` | Complete SVG: tube section, side view, baffles and labels | Colors, canvas, text; tube centers must match geometry |

Current UI branding is retained. Some CSS selectors and `st._bottom` depend on the pinned Streamlit version. The simplified backend implements the UI contract, not every production behavior.

[graphics_sources.json](../educational_agent/graphics_sources.json) records copied-file and SVG-function hashes for initial-copy verification. Customization naturally changes them.

### Optional model image

SVG requires no model. Generated images default to disabled. Enable in `.env`:

```dotenv
AGENT_MODE=live
GAPGPT_API_KEY=YOUR_OWN_KEY
GAPGPT_IMAGE_ENABLED=true
GAPGPT_IMAGE_MODEL=YOUR_IMAGE_MODEL
GAPGPT_FALLBACK_MODEL=YOUR_VISION_CAPABLE_CHAT_MODEL
```

The image model must support the endpoint and reference required by [image_gen.py](../educational_agent/image_gen.py). The chat model must accept images for visual review. Imaging failure does not remove numerical results. References use this run's data; generated images are conceptual.

## Stage 7 — Reports and output

[he_agent/calculation_report.py](../educational_agent/he_agent/calculation_report.py) converts Python results into Markdown: duty, LMTD, F, area, tube count, shell diameter, assumptions and input JSON. Add numerical substitutions, charts and complete title localization here for fuller reporting. The main title is Persian/English; part of the example report remains English.

Each request writes to `output/chats/runs/CHAT_ID/RUN_ID/`:

| Output | Contents |
|---|---|
| `temp.json` | Validated example input |
| `calculation_result.json` | Results, geometry, checks and assumptions |
| `calculation_report.md` | Readable report |
| `preliminary_design.svg` | Schematic using the full project function |
| `image_reference.png` | Optional reference |
| `image_status.json` | Generation and verification status |
| `exchanger_….png/jpg/webp` | Image if generation and review succeed |

Reports are saved before images; image status appears in chat. Detailed production translation/planner traces are not generated here.

## Reading and development order

1. [main.py](../educational_agent/main.py) and [app.py](../educational_agent/app.py): input and overall flow.
2. `tools.py` and example JSON: data contract.
3. [solvers.py](../educational_agent/solvers.py) and `thermal_sizing.py`: solving and balance.
4. `design_defaults.json`: assumptions' effects on tubes and shell.
5. [server.py](../educational_agent/server.py): user, memory and queue.
6. [ui.py](../educational_agent/ui.py) and CSS: colors, wording and layout.
7. Enable models; extend evidence, translation, summaries and tool selection.

## Publishing and changing the package

This folder can be a standalone repository or remain in the main repository; both structures are supported. Check the repository page and latest commit for publication status.

[project_manifest.json](../educational_agent/project_manifest.json) lists allowed install files and hashes. After educational edits, run at repository root:

```powershell
python refresh_manifest.py
```

Only listed files are rehashed. Add new files explicitly:

```powershell
python refresh_manifest.py --add he_agent/new_tool.py
```

`.env`, outputs and the virtual environment are excluded. Hashes check content consistency, not security signatures. Text hashing ignores LF/CRLF differences so Git checkouts work equally on Windows/Linux. The complete Persian [ROADMAP_FA.md](../educational_agent/ROADMAP_FA.md) is also copied with Desktop installation.

## Intentional differences from production

| Topic | Educational edition | Production project |
|---|---|---|
| Graphics | Complete code, simplified backend | Same graphics, full backend |
| Routing | Small rules or short cloud classification | More extensive policy/context |
| Translation/extraction | Direct Persian, limited literal evidence, fixed units | Protected translation and stricter matching |
| Tools | Fixed host order | Cloud selection among eligible tools |
| Engineering | Water, constant cp, 1–2, simple square packing | Broader properties, tools and geometry |
| Memory | Exact result, eight-message window | Exact result, rolling summary |
| Storage/worker | JSON, one thread | SQLite, separate worker |
| Errors/stop | Bounded retries, cooperative cancellation | More extensive reporting and recovery |

These differences are exercises: understand architecture through short code, then extend each part.

## Verification of the prepared edition

Checks in the existing environment covered the no-API path, example calculation, modified JSON, rejection of unbalanced/invalid input, `R=1`, SVG, chat persistence/management and downloads. Streamlit programmatic testing covered opening the full UI, submitting the example, themes, languages and new chats. Programmatic UI tests do not replace browser visual review.

The fixed example with package assumptions gives `Q = 6,688,000 W`, `LMTD ≈ 24.663 K`, `F ≈ 0.942046` and `A ≈ 287.8575 m²`.

Installer copying and validation were also checked in a test destination. Real model services, cloud imaging and fresh online dependency installation were outside offline verification. Target repository: `FANTOM-afk/he-shell-and-tube-generator`.

</div>
