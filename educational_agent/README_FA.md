# ایجنت آموزشی مبدل حرارتی

این نسخه منطق ساده‌شده و گرافیک کامل دارد. راهنمای فارسی کامل در `ROADMAP_FA.md` کنار این فایل است.

## اجرای سریع ویندوز

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe server.py
```

پایتون ۳٫۱۲ یا جدیدتر لازم است. رابط روی `http://127.0.0.1:8501` در دسترس است.
اگر با اسکریپت دسکتاپ نصب کرده‌اید، `run.bat` را اجرا کنید.

در چت `/demo` بفرستید یا محتوای `examples/water_case.json` را ارسال کنید.
حالت پیش‌فرض به مدل یا کلید API نیاز ندارد؛ نصب وابستگی‌ها اینترنت می‌خواهد.
برای مدل واقعی، `.env` را طبق راهنما تنظیم کنید.

ترمینال: `.\.venv\Scripts\python.exe main.py`.
نمونهٔ آموزشی جایگزین محاسبات و کنترل‌های کامل پروژهٔ اصلی نیست.
