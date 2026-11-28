[فارسی](README_FA.md) | [English](README_EN.md)

# Educational heat exchanger agent

This edition combines simplified logic with the complete graphics. The complete Persian guide is in `ROADMAP_FA.md` beside this file; its English version is `ROADMAP_EN.md`.

## Quick Windows launch

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe server.py
```

Python 3.12 or newer is required. The interface is available at `http://127.0.0.1:8501`.
If installed with the Desktop script, run `run.bat`.

Send `/demo` in chat or submit the contents of `examples/water_case.json`.
Default mode requires no model or API key; dependency installation requires internet.
For live models, configure `.env` following the guide.

Terminal: `.\.venv\Scripts\python.exe main.py`.
This teaching example does not replace the full production project's calculations and checks.

## License

This project is licensed under the [MIT License](LICENSE).
Copyright (c) 2026 FANTOM-afk.

---

Made with ❤️ by FANTOM-afk
