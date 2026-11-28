[فارسی](CUSTOMIZATION_FA.md) | [English](CUSTOMIZATION_EN.md)

# Customization guide

Start with the [architecture map](ARCHITECTURE.md). Change one boundary at a time and run the offline checks after modifying Python code.

| Goal | Edit | Keep in mind |
|---|---|---|
| Change assistant behavior | `educational_agent/config/AGENT_PROFILE.md` | Restart to reload the profile; calculations must stay tool-grounded |
| Change provider/model | `educational_agent/.env` | Set your own keys locally; the example intentionally contains none |
| Change visual brand | `ui.py`: `COPY`, wordmark markup and `LOGO`; `assets/calendula.jpg` | Profile text alone does not rename the interface |
| Adjust colors and layout | `assets/workspace.css`, `.streamlit/config.toml` | CSS container names must still match the UI |
| Change starter questions | `ui.py`: `STARTERS` | Free-text starter questions need live mode; `/demo` works offline |
| Change thinking animation | `ui.py`: `THINKING_LINES`, `thinking_markup`; CSS keyframes | Keep RTL prose and LTR signal symbols separated |
| Adjust initial scroll | `he_agent/chat_navigation.py` | Stop following as soon as the user scrolls or interacts |
| Change the fixed teaching case | `examples/water_case.json` | Keep both sides energy-balanced |
| Adjust trial dimensions | `config/design_defaults.json` | Preserve positive effective length, inner diameter and valid spacing |
| Add an input field | `he_agent/tools.py` plus solver and example | Add units, source checks and report support together |
| Add unit conversion | Intake boundary | Verify source units before converting; do not let the model silently convert |
| Add a calculation tool | `calculation_tools.py`, `solvers.py` | Only allow registered operations whose prerequisites are satisfied |
| Replace storage | `server.py` | Preserve the interface contract below |
| Add real summaries | `he_agent/sumruzer.py` | Keep summaries scoped to a chat and preserve exact numerical case memory separately |
| Change SVG | `preliminary_design.py`: `save_schematic` | Match the explicit tube centers and count |
| Change generated-image style | `image_gen.py`: `_build_prompt` | Numerical engineering data stays authoritative; images are conceptual |
| Change image verification | `image_workflow.py`: `validate_result_image` | The chat model must accept image input |

## Full-interface backend contract

The copied interface expects the following service methods. If you replace the teaching server with your own backend, keep these methods or add an adapter.

| Object | Methods |
|---|---|
| `ChatService` | `submit`, `cancel`, `artifacts`, `run_directory`, `close` |
| `ChatStore` | `chat`, `message`, `messages`, `has_messages`, `pending`, `list_chats`, `rename`, `set_flag`, `set_local_model`, `delete`, `export`, `queue_position` |
| Formatting helpers | `detect_language`, `text_direction` |
| Shared service registry | `get_service` |

Chat records include `id`, `title`, `auto_title`, `language`, `pinned`, `archived`, `updated_at` and `use_local_model`. Message records include `id`, `chat_id`, `role`, `content`, `status`, `stage`, `language` and `run_id`. Pending stages drive the thinking indicator. Artifact keys must match entries in the interface's label dictionary.

## Updating the distributable

The Desktop installer copies only the explicit manifest payload and verifies its hashes first. After editing existing files, run from the repository root:

```powershell
python refresh_manifest.py
```

For a new runtime file:

```powershell
python refresh_manifest.py --add he_agent/new_tool.py
```

The added path is relative to `educational_agent`. Local `.env`, virtual environments, caches and output folders are excluded. The Persian guide is refreshed with the installation payload. Checksums detect mismatched package contents; they are not a digital signature.

The full graphic-source hashes describe the original snapshot. Customized graphics will differ from that snapshot by design.
