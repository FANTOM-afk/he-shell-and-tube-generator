[فارسی](ARCHITECTURE_FA.md) | [English](ARCHITECTURE_EN.md)

# معماری

مدل زبانی گفت‌وگو و در حالت زنده، مسیریابی و استخراج محدود را انجام می‌دهد. همهٔ نتایج عددی متعلق به پایتون‌اند. این مخزن نسخهٔ آموزشی ایجنت بزرگ‌تری است: بک‌اند کوتاه شده ولی رابط و پیاده‌سازی گرافیک کامل حفظ شده‌اند.

## چرخهٔ درخواست

```mermaid
flowchart TD
    UI["رابط چت یا ترمینال"] --> Router["مسیریابی درخواست"]
    Router --> Chat["گفت‌وگو یا توضیح"]
    Router --> Intake["استخراج و اعتبارسنجی ورودی"]
    Intake --> Tools["ابزارهای محاسباتی پایتون"]
    Tools --> Report["نتیجهٔ ذخیره‌شده، Markdown و SVG"]
    Report --> UI
    Chat --> UI
```

حالت آفلاین فقط JSON صریح یا مثال ثابت `/demo` را محاسبه می‌کند. حالت زنده متن آزاد را دسته‌بندی و مسئلهٔ کامل آب/آب را استخراج می‌کند. ترجمهٔ محافظت‌شده و تطبیق کامل منبع ایجنت اصلی در این نسخه پیاده‌سازی نشده‌اند.

## نقشهٔ اجزا

| جزء | فایل | مسئولیت |
|---|---|---|
| هماهنگ‌کننده | [app.py](../educational_agent/app.py) | اتصال مسیریابی، استخراج، محاسبهٔ قطعی، گزارش و گفت‌وگو |
| ترمینال | [main.py](../educational_agent/main.py) | حلقهٔ تعاملی، زمینهٔ اخیر و مسئلهٔ دقیق عددی |
| رابط کامل | [ui.py](../educational_agent/ui.py) | محیط چت، نوار کناری، تم، زبان، انیمیشن، دانلود و کنترل‌ها |
| بک‌اند آموزشی | [server.py](../educational_agent/server.py) | ذخیرهٔ JSON، مدیریت چت، صف FIFO و قرارداد UI |
| هویت | [AGENT_PROFILE.md](../educational_agent/config/AGENT_PROFILE.md) | زبان، لحن، عمق توضیح و رفتار متکی بر ابزار |
| دریافت مسئله | [tools.py](../educational_agent/he_agent/tools.py) | فیلد اجباری، واحد معتبر، عدد متناهی و استخراج محدود |
| مسیریابی | [message_routing.py](../educational_agent/he_agent/message_routing.py) | مسیریاب کوچک نمایشی؛ تشخیص زنده در هماهنگ‌کننده |
| شاهد | [source_evidence.py](../educational_agent/he_agent/source_evidence.py) | نقل‌قول لفظی منبع و بررسی توکن عددی |
| ورودی فارسی | [persian_intake.py](../educational_agent/he_agent/persian_intake.py) | حفظ متن اصلی و کنترل دادهٔ استخراج‌شده |
| طرح ترجمه | [translation_provider.py](../educational_agent/he_agent/translation_provider.py) | ترجمهٔ اختیاری توضیح؛ بدون خط لولهٔ ترجمهٔ ورودی عددی |
| رابط ابری | [cloud_fallback.py](../educational_agent/he_agent/cloud_fallback.py) | درخواست تکمیل ابری سازگار با OpenAI |
| سیاست تلاش مجدد | [retry_policy.py](../educational_agent/he_agent/retry_policy.py) | تلاش محدود پیرامون درخواست ارائه‌دهنده |
| رجیستری ابزار | [calculation_tools.py](../educational_agent/he_agent/calculation_tools.py) | عملیات صریح مورد تأیید میزبان؛ ترتیب ثابت این نسخه |
| خط لولهٔ سالور | [solvers.py](../educational_agent/solvers.py) | اعتبارسنجی، بارگذاری تنظیمات، حرارت و هندسه |
| سالور حرارتی | [thermal_sizing.py](../educational_agent/he_agent/thermal_sizing.py) | بار، موازنه، LMTD مخالف، F آرایش 1–2 و سطح |
| هندسهٔ مقدماتی | [preliminary_design.py](../educational_agent/he_agent/preliminary_design.py) | جانمایی مربعی ساده و تابع کامل SVG اصلی |
| پیش‌فرض عددی | [design_defaults.json](../educational_agent/config/design_defaults.json) | خواص ثابت و هندسهٔ آزمایشی صریح |
| گزارش | [calculation_report.py](../educational_agent/he_agent/calculation_report.py) | Markdown از نتایج ذخیره‌شده |
| حافظهٔ مسئله | [conversation_memory.py](../educational_agent/he_agent/conversation_memory.py) | آخرین مسئلهٔ موفق فقط در چت جاری |
| زمینهٔ متنی | [sumruzer.py](../educational_agent/he_agent/sumruzer.py) | هشت پیام تکمیل‌شدهٔ اخیر؛ بدون خلاصهٔ تولیدشده |
| worker | [agent_worker.py](../educational_agent/he_agent/agent_worker.py) | لایهٔ نازک اجرا پیرامون هماهنگ‌کننده |
| سرویس مشترک | [runtime_services.py](../educational_agent/he_agent/runtime_services.py) | یک سرویس برای هر پوشهٔ داده در فرایند |
| رندر Markdown | [chat_rendering.py](../educational_agent/he_agent/chat_rendering.py) | آماده‌سازی کامل Markdown و فرمول با حفظ کد |
| پیمایش | [chat_navigation.py](../educational_agent/he_agent/chat_navigation.py) | اسکرول اولیه و قطع دنبال‌کردن با تعامل کاربر |
| ظاهر | [workspace.css](../educational_agent/assets/workspace.css) | استایل واکنش‌گرا و انیمیشن کامل |
| API تصویر | [image_gen.py](../educational_agent/image_gen.py) | پیاده‌سازی کامل تصویر مبتنی بر مرجع |
| گردش تصویر | [image_workflow.py](../educational_agent/he_agent/image_workflow.py) | رسم مرجع، تولید، بازبینی دیداری و ثبت وضعیت کامل |

## مرز محاسبات عددی

ورودی‌ها بر حسب kg/s، سلسیوس و W/(m²·K) هستند. فقط آب مایع با یک گذر پوسته و دو گذر لوله پشتیبانی می‌شود. خواص ثابت آب از تنظیمات می‌آیند. سالور موازنه را کنترل و F بزرگ‌تر از حد تنظیم‌شده، پیش‌فرض 0.85، را الزام می‌کند.

در موازنهٔ داخل تلرانس، میانگین بار گرم و سرد برای سطح به کار می‌رود. تعداد آزمایشی لوله زوج است و مختصات جانمایی مربعی، قطر پوستهٔ دربرگیرنده را تعیین می‌کند. این فرض‌های اولیه تأیید مکانیکی یا هیدرولیکی نیستند.

فشار، جوشش، افت فشار، محاسبهٔ رسوب، انتخاب جنس و انطباق با کد خارج از این سالور آموزشی‌اند. سالور اصلی دامنهٔ بزرگ‌تری دارد.

## وضعیت و لغو

چت‌ها در `output/chats/chats.json` ذخیره می‌شوند. هر اجرا پوشهٔ جدا زیر `output/chats/runs/CHAT_ID/RUN_ID/` دارد. حافظهٔ دقیق مسئله از متن مکالمه جداست. محاسبهٔ جدید از پیام جدید استخراج می‌کند و اعداد مسئلهٔ قبلی را وارد نمی‌کند.

یک ترد پس‌زمینه درخواست‌ها را به ترتیب ارسال پردازش می‌کند. لغو مشارکتی است؛ درخواست شبکهٔ شروع‌شده ممکن است تا timeout ادامه یابد. ذخیره‌ساز JSON برای یک فرایند برنامه در هر پوشهٔ داده است. نسخهٔ اصلی پایگاه داده و worker فرایندی جدا دارد.

