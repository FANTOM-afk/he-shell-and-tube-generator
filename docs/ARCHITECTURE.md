[فارسی](ARCHITECTURE_FA.md) | [English](ARCHITECTURE_EN.md)

# Architecture

The language model handles conversation and, in live mode, limited routing and extraction. Python owns every numerical result. This repository is a teaching edition of a larger agent: backend code is shortened, while the existing interface and graphic implementations are preserved in full.

## Request lifecycle

```mermaid
flowchart TD
    UI["Chat UI or terminal"] --> Router["Request routing"]
    Router --> Chat["Dialogue or explanation"]
    Router --> Intake["Input extraction and validation"]
    Intake --> Tools["Python calculation tools"]
    Tools --> Report["Saved result, Markdown and SVG"]
    Report --> UI
    Chat --> UI
```

Offline mode only calculates explicit JSON or the fixed `/demo` example. Live mode classifies free text and can extract a complete water/water case. It does not implement the production agent's protected translation and full source verification.

## Component map

| Component | File | Responsibility |
|---|---|---|
| Orchestrator | [app.py](../educational_agent/app.py) | Connect routing, extraction, deterministic computation, reporting and model dialogue |
| Terminal | [main.py](../educational_agent/main.py) | Interactive loop, recent context and exact numerical case |
| Full interface | [ui.py](../educational_agent/ui.py) | Chat workspace, sidebar, theme, language, animation, downloads and controls |
| Teaching backend | [server.py](../educational_agent/server.py) | JSON persistence, conversation management, FIFO queue and UI contract |
| Identity | [AGENT_PROFILE.md](../educational_agent/config/AGENT_PROFILE.md) | Language, tone, explanation depth and tool-grounded behavior |
| Intake | [tools.py](../educational_agent/he_agent/tools.py) | Required fields, supported units, finite numbers and constrained extraction |
| Routing | [message_routing.py](../educational_agent/he_agent/message_routing.py) | Small demo router; live classification is in the orchestrator |
| Evidence | [source_evidence.py](../educational_agent/he_agent/source_evidence.py) | Literal source quotation and numeric-token checks |
| Persian input | [persian_intake.py](../educational_agent/he_agent/persian_intake.py) | Preserve original text and check extracted facts |
| Translation sketch | [translation_provider.py](../educational_agent/he_agent/translation_provider.py) | Optional explanation translation; not a numeric-input translation pipeline |
| Cloud adapter | [cloud_fallback.py](../educational_agent/he_agent/cloud_fallback.py) | OpenAI-compatible cloud completion requests |
| Retry policy | [retry_policy.py](../educational_agent/he_agent/retry_policy.py) | Bounded retries around provider requests |
| Tool registry | [calculation_tools.py](../educational_agent/he_agent/calculation_tools.py) | Explicit host-approved operations; fixed order in this edition |
| Solver pipeline | [solvers.py](../educational_agent/solvers.py) | Validate input, load settings, compute thermal results and geometry |
| Thermal solver | [thermal_sizing.py](../educational_agent/he_agent/thermal_sizing.py) | Heat duty, balance, counterflow LMTD, 1–2 F and required area |
| Preliminary geometry | [preliminary_design.py](../educational_agent/he_agent/preliminary_design.py) | Simple square packing and the full original SVG drawing function |
| Numerical defaults | [design_defaults.json](../educational_agent/config/design_defaults.json) | Explicit constant properties and trial geometry |
| Report | [calculation_report.py](../educational_agent/he_agent/calculation_report.py) | Markdown using saved solver results |
| Case memory | [conversation_memory.py](../educational_agent/he_agent/conversation_memory.py) | Last successful case from the current conversation only |
| Text context | [sumruzer.py](../educational_agent/he_agent/sumruzer.py) | Last eight completed messages; no generated summary here |
| Worker | [agent_worker.py](../educational_agent/he_agent/agent_worker.py) | Thin worker facade around the orchestrator |
| Shared service | [runtime_services.py](../educational_agent/he_agent/runtime_services.py) | One service per data directory in the application process |
| Markdown rendering | [chat_rendering.py](../educational_agent/he_agent/chat_rendering.py) | Full code-safe Markdown and math preparation |
| Navigation | [chat_navigation.py](../educational_agent/he_agent/chat_navigation.py) | Full initial scroll and user-interruption behavior |
| Styling | [workspace.css](../educational_agent/assets/workspace.css) | Complete responsive styling and animations |
| Image API | [image_gen.py](../educational_agent/image_gen.py) | Full reference-based image generation implementation |
| Image workflow | [image_workflow.py](../educational_agent/he_agent/image_workflow.py) | Full reference drawing, generation, visual validation and status recording |

## Numerical boundary

Input fields use kg/s, degrees Celsius and W/(m²·K). Only a 1-shell/2-tube-pass liquid-water case is supported. Constant water properties come from the settings file. The solver checks energy balance and requires F greater than the configured minimum (0.85 by default).

When balance is within tolerance, the mean of hot-side and cold-side heat duties sizes the required area. The trial tube count is even, and square-packing coordinates determine the enclosing shell diameter. These are preliminary assumptions, not a mechanical or hydraulic approval.

Pressure, boiling, pressure drop, fouling calculations, material selection and code compliance are outside this teaching solver. The production solver has a larger scope.

## State and cancellation

Chats are saved to `output/chats/chats.json`. Each run has a separate folder under `output/chats/runs/CHAT_ID/RUN_ID/`. Exact case memory is separate from conversational text. A new calculation extracts from the new message rather than injecting prior case numbers.

The single background thread processes requests in submission order. Cancellation is cooperative; a network request already in progress may run until its timeout. This JSON store is intended for one application process per data directory. Production uses a database and an isolated worker process.
