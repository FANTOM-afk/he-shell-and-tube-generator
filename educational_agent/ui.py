r"""Calendula chat workspace. Run: .venv\Scripts\python.exe server.py"""

from __future__ import annotations

import base64
from datetime import datetime
from html import escape
import os
from pathlib import Path
import time
from zoneinfo import ZoneInfo

import streamlit as st
import streamlit.components.v1 as components

import app
from he_agent.chat_rendering import markdown_segments, prepare_markdown, prose_for_direction
from he_agent.chat_navigation import latest_message_scroll_script
from server import BusyChatError, ChatService, DEFAULT_DATA_DIR, detect_language, text_direction
from he_agent.runtime_services import get_service


ROOT = Path(__file__).resolve().parent
LOGO = ROOT / "assets" / "calendula.jpg"
THINKING_LINES = ("... --- .... . .. .-..", "-- .. ... .... .-", "-.. .. -. .-")

COPY = {
    "fa": {
        "new": "گفتگوی تازه", "search": "جستجو در گفتگوها", "recent": "گفتگوهای اخیر",
        "pinned": "سنجاق‌شده", "today": "امروز", "earlier": "پیش‌تر", "archive": "بایگانی",
        "none": "گفتگویی پیدا نشد.", "local": "گفتگوها روی همین دستگاه ذخیره می‌شوند",
        "workspace": "میزکار طراحی مبدل حرارتی", "hero": "امروز چه چیزی طراحی کنیم؟",
        "intro": "از داده‌های حرارتی تا یک طرح روشن؛ قدم‌به‌قدم با کالندولا.",
        "design": "یک طراحی اولیه بساز", "design_sub": "از داده‌های حرارتی شروع کنیم",
        "thermal": "محاسبات حرارتی را بررسی کن", "thermal_sub": "بار حرارتی، LMTD و سطح موردنیاز",
        "learn": "یک مفهوم را توضیح بده", "learn_sub": "روشن، ساده و با زبان مهندسی",
        "placeholder": "مسئله‌ات را بنویس، یا از کالندولا بپرس…",
        "menu": "مدیریت گفتگو", "rename": "تغییر نام", "title": "نام گفتگو", "save": "ذخیره",
        "pin": "سنجاق کن", "unpin": "برداشتن سنجاق", "archive_action": "بایگانی کن",
        "restore": "بازگرداندن گفتگو", "delete": "حذف گفتگو", "delete_title": "این گفتگو حذف شود؟",
        "delete_info": "پیام‌های این گفتگو حذف می‌شوند. فایل‌های محاسبات قبلی باقی می‌مانند.",
        "cancel": "انصراف", "export": "دریافت گفتگو", "files": "نتایج و فایل‌های این پاسخ",
        "intake": "داده‌های استخراج‌شده", "calculation": "نتایج JSON", "report": "گزارش کامل Markdown", "drawing": "نقشهٔ اولیه",
        "queued": "در صف پاسخ…", "reading": "در حال خواندن پیام…",
        "calculating": "در حال محاسبه و آماده‌کردن طرح…", "reporting": "در حال آماده‌کردن پاسخ نهایی…",
        "archived_notice": "این گفتگو بایگانی شده است. برای ادامه آن را بازگردان.",
        "retry": "دوباره تلاش کن", "failed": "درخواست کامل نشد", "busy": "پاسخ این گفتگو هنوز در حال آماده‌شدن است.",
        "saved": "تغییرات ذخیره شد", "technical": "طرح اولیه · قابل بازبینی", "assistant": "کالندولا", "you": "شما",
        "archive_empty": "هنوز گفتگوی بایگانی‌شده‌ای نداری.", "close": "بستن", "stop": "توقف پاسخ‌دهی",
    },
    "en": {
        "new": "New conversation", "search": "Search conversations", "recent": "Recent conversations",
        "pinned": "Pinned", "today": "Today", "earlier": "Earlier", "archive": "Archive",
        "none": "No conversations found.", "local": "Conversations saved on this device",
        "workspace": "Heat exchanger design workspace", "hero": "What will we design today?",
        "intro": "From thermal data to a clearer design. One thoughtful step at a time.",
        "design": "Create a preliminary design", "design_sub": "Start with your thermal data",
        "thermal": "Check the thermal sizing", "thermal_sub": "Heat duty, LMTD and required area",
        "learn": "Explore an engineering idea", "learn_sub": "Clear explanations, without the noise",
        "placeholder": "Describe your problem, or ask Calendula…",
        "menu": "Manage conversation", "rename": "Rename", "title": "Conversation name", "save": "Save",
        "pin": "Pin conversation", "unpin": "Unpin", "archive_action": "Archive conversation",
        "restore": "Restore conversation", "delete": "Delete conversation", "delete_title": "Delete this conversation?",
        "delete_info": "Messages will be removed. Previous calculation files will be retained.",
        "cancel": "Cancel", "export": "Download conversation", "files": "Results and files",
        "intake": "Extracted inputs", "calculation": "Calculation JSON", "report": "Full Markdown report", "drawing": "Preliminary drawing",
        "queued": "Waiting for a response…", "reading": "Reading your message…",
        "calculating": "Calculating and preparing the design…", "reporting": "Preparing the final response…",
        "archived_notice": "This conversation is archived. Restore it to continue.",
        "retry": "Try again", "failed": "Request not completed", "busy": "A response is still being prepared in this conversation.",
        "saved": "Changes saved", "technical": "Preliminary · open to refinement", "assistant": "Calendula", "you": "You",
        "archive_empty": "No archived conversations yet.", "close": "Close", "stop": "Stop response",
    },
}

COPY["fa"].update({"imaging": "در حال ساخت تصویر مفهومی مبدل…",
                   "illustration": "تصویر مبدل",
                   "image_caption": "تصویر مفهومی تولیدشده با GapGPT؛ نقشهٔ ساخت نیست."})
COPY["en"].update({"imaging": "Creating the conceptual exchanger image…",
                   "illustration": "Exchanger image",
                   "image_caption": "Conceptual image generated with GapGPT; not a fabrication drawing."})
COPY["fa"]["queue_position"] = "در صف پردازش · نوبت شما: {position}"
COPY["en"]["queue_position"] = "Waiting in the queue · your position: {position}"
COPY["fa"]["conversations"] = "گفتگوها"
COPY["en"]["conversations"] = "Conversations"
COPY["fa"].update({"empty_chats": "هنوز گفتگویی نداری.", "empty_chats_sub": "با یک پیام، اولین گفتگو را شروع کن.",
                   "search_results": "نتایج جستجو", "search_hint": "عبارت دیگری را جستجو کن."})
COPY["en"].update({"empty_chats": "No conversations yet.", "empty_chats_sub": "Send a message to start your first conversation.",
                   "search_results": "Search results", "search_hint": "Try a different search."})
COPY["fa"].update({"translating": "در حال خواندن و ترجمهٔ کنترل‌شدهٔ مسئله…",
                   "repairing_translation": "در حال اصلاح ترجمه با حفظ داده‌های اصلی…",
                   "extracting": "مدل ابری داده‌ها را استخراج می‌کند و برنامه آن‌ها را با متن اصلی می‌سنجد…",
                   "translation": "گزارش ترجمه و تطبیق"})
COPY["en"].update({"translating": "Reading and translating protected problem data…",
                   "repairing_translation": "Repairing the translation while preserving original data…",
                   "extracting": "Extracting inputs with the cloud model and checking them against the source…",
                   "translation": "Translation audit"})
COPY["fa"]["repairing_extraction"] = "در حال اصلاح استخراج و تطبیق دوبارهٔ داده‌ها…"
COPY["en"]["repairing_extraction"] = "Repairing extraction and rechecking source data…"
COPY["fa"].update({"retrying": "در حال تلاش دوبارهٔ همان مرحله…", "recovering": "در حال بازیابی اجرای متوقف‌شده…", "retries": "گزارش تلاش‌های مجدد"})
COPY["en"].update({"retrying": "Retrying the current stage…", "recovering": "Recovering the interrupted worker…", "retries": "Retry audit"})
COPY["fa"]["cloud_fallback"] = "مدل محلی پاسخ معتبر نداد؛ در حال ادامه با مدل پشتیبان ابری…"
COPY["en"]["cloud_fallback"] = "Continuing with the cloud backup after a local model failure…"
COPY["fa"]["fallback"] = "گزارش مسیر و نقش مدل‌ها"
COPY["en"]["fallback"] = "Model routing and execution audit"
COPY["fa"]["cloud_review"] = "محاسبه متوقف است؛ در حال بررسی سؤال با ایجنت ابری…"
COPY["en"]["cloud_review"] = "Calculation blocked; the cloud agent is reviewing your question…"
COPY["fa"]["cloud_routing"] = "مدل ابری در حال تشخیص نوع پیام است…"
COPY["en"]["cloud_routing"] = "The cloud model is classifying your message…"
COPY["fa"]["cloud_explanation"] = "مدل ابری در حال توضیح پاسخ مسئله است…"
COPY["en"]["cloud_explanation"] = "The cloud model is explaining the existing solution…"
COPY["fa"]["summarizing"] = "در حال خلاصه‌کردن زمینهٔ این چت با مدل ابری…"
COPY["en"]["summarizing"] = "Summarizing this conversation with the cloud model…"
COPY["fa"].update({"calculation_tools": "مسیر و خروجی ابزارهای محاسبه", "routing_policy": "گفت‌وگو با مدل محلی · استخراج و محاسبه با مدل ابری",
                   "cloud_processing": "در حال پردازش با مدل ابری."})
COPY["en"].update({"calculation_tools": "Calculation tool calls", "routing_policy": "Local chat · Cloud extraction and calculation",
                   "cloud_processing": "Processing with the cloud model."})
COPY["fa"].update({"all_cloud": "همهٔ کارها با مدل ابری", "all_cloud_hint":
    "با روشن‌کردن این گزینه، چت و توضیح جواب‌ها هم با مدل ابری انجام می‌شود.",
    "all_cloud_active": "چت، استخراج و محاسبه با مدل ابری"})
COPY["en"].update({"all_cloud": "Use cloud for everything", "all_cloud_hint":
    "Enable to use the cloud model for chat and solution explanations too.",
    "all_cloud_active": "Cloud chat, extraction and calculation"})

STARTERS = {
    "design": "Create a preliminary design of a shell-and-tube heat exchanger using default choices for missing design dimensions. Hot water flows at 80 kg/s from 60 C to 40 C. Cold water flows at 160 kg/s from 20 C to 30 C. Calculate the required area, preliminary tube count and shell diameter, and generate a preliminary drawing.",
    "thermal": "Perform the thermal sizing of a shell-and-tube heat exchanger. Hot water flows at 80 kg/s from 60 C to 40 C; cold water flows at 160 kg/s from 20 C to 30 C. Both streams operate at 101325 Pa absolute. Use 1 shell pass, 2 tube passes and a dirty overall coefficient of 1000 W/m2K. Calculate heat duty, check the energy balance, calculate LMTD and F, verify F > 0.85 and determine the required area.",
    "learn": "Explain what the LMTD correction factor F means in a shell-and-tube heat exchanger, and why it matters for preliminary design.",
}


@st.cache_resource
def service(data_directory, backend_revision=None):
    return get_service(data_directory, lambda: ChatService(data_directory))


@st.cache_data
def logo_data():
    return base64.b64encode(LOGO.read_bytes()).decode("ascii")


def emblem(size="small"):
    return f'<div class="cal-emblem cal-emblem-{size}"><img src="data:image/jpeg;base64,{logo_data()}" alt="Calendula logo"></div>'


def css(language, dark=False):
    direction = "rtl" if language == "fa" else "ltr"
    palette = {
        "page": "#131c22", "sidebar": "#18242c", "surface": "#1e2c35", "raised": "#24343e",
        "ink": "#e0ebee", "muted": "#a1b3bc", "line": "#31434e", "accent": "#eba76d",
        "selected": "#2b414d", "warm": "#3c2d25", "warm-ink": "#f2bc8f", "composer": "#1d2a33",
    } if dark else {
        "page": "#fbfbfa", "sidebar": "#f0f3f3", "surface": "#ffffff", "raised": "#edf2f3",
        "ink": "#294653", "muted": "#6f858e", "line": "#dce5e7", "accent": "#b96b2d",
        "selected": "#dfe8eb", "warm": "#faead9", "warm-ink": "#67401e", "composer": "#ffffff",
    }
    send_left, send_right = ("12px", "auto") if language == "fa" else ("auto", "12px")
    hint_left, hint_right = ("auto", "20px") if language == "fa" else ("20px", "auto")
    hint = "ارسال با اینتر · خط بعد با شیفت و اینتر" if language == "fa" else "Enter to send · Shift + Enter for a new line"
    palette.update({
        "direction": direction,
        "text-align": "right" if language == "fa" else "left",
        "send-left": send_left, "send-right": send_right,
        "hint-left": hint_left, "hint-right": hint_right,
        "send-rotation": "rotate(180deg)" if language == "fa" else "none",
        "composer-hint": f'"{hint}"',
    })
    variables = ";".join(f"--cal-{name}:{value}" for name, value in palette.items())
    stylesheet = (ROOT / "assets" / "workspace.css").read_text(encoding="utf-8")
    st.markdown(
        f'<style id="calendula-theme-styles">:root {{{variables}; '
        f'color-scheme:{"dark" if dark else "light"};}}\n{stylesheet}</style>',
        unsafe_allow_html=True,
    )


def set_active(identifier):
    st.session_state.active_chat = identifier
    st.session_state.pop("manage_dialog", None)
    st.session_state.pop("last_scrolled_chat", None)
    st.session_state["fresh_messages"] = set()


def display_title(chat, labels):
    if chat["auto_title"] and chat["title"] in ("گفتگوی تازه", "New conversation"):
        return labels["new"]
    return chat["title"]


def new_conversation(backend, language):
    # A draft exists only in this browser session, never in the sidebar/database.
    set_active(None)
    st.session_state["draft_version"] = st.session_state.get("draft_version", 0) + 1
    st.session_state["chat_search"] = ""
    st.session_state["show_archived"] = False


def current_chat(backend, language):
    identifier = st.session_state.get("active_chat")
    if identifier:
        try:
            chat = backend.store.chat(identifier)
            if backend.store.has_messages(identifier):
                return chat
        except (KeyError, ValueError):
            pass  # Deleted elsewhere, or an empty draft left by an older version.
        set_active(None)
    return {"id": None, "title": COPY[language]["new"], "auto_title": True,
            "language": language, "pinned": False, "archived": False,
            "use_local_model": not st.session_state.get("draft_all_cloud", False)}


def toggle_theme():
    st.session_state.dark_mode = not st.session_state.get("dark_mode", False)
    st.query_params["theme"] = "dark" if st.session_state.dark_mode else "light"


def change_cloud_mode(backend, identifier, key):
    enabled = bool(st.session_state[key])
    if identifier:
        backend.store.set_local_model(identifier, not enabled)
    else:
        st.session_state["draft_all_cloud"] = enabled


def send(backend, identifier, prompt, language):
    try:
        mode = (backend.store.chat(identifier).get("use_local_model", True) if identifier else
                not st.session_state.get("draft_all_cloud", False))
        options = {"use_local_model": mode} if hasattr(backend.store, "set_local_model") else {}
        response_id = backend.submit(identifier, prompt, detect_language(prompt, language), **options)
        response = backend.store.message(response_id)
        identifier = response["chat_id"]
        st.session_state.active_chat = identifier
        fresh = st.session_state.setdefault("fresh_messages", set())
        fresh.update(row["id"] for row in backend.store.messages(identifier)
                     if row["run_id"] == response["run_id"])
    except (ValueError, BusyChatError) as exc:
        st.toast(str(exc))
    st.rerun()


def close_dialog():
    st.session_state.pop("manage_dialog", None)


def stop_response(backend, chat_id, message_id):
    if backend.cancel(chat_id, message_id):
        st.session_state.setdefault("fresh_messages", set()).discard(message_id)


@st.dialog("Calendula", width="small", on_dismiss=close_dialog)
def rename_dialog(backend, identifier, labels):
    st.subheader(labels["rename"])
    with st.form("rename_form"):
        title = st.text_input(labels["title"], value=backend.store.chat(identifier)["title"], max_chars=120)
        if st.form_submit_button(labels["save"], type="primary", use_container_width=True):
            if title.strip():
                backend.store.rename(identifier, title)
                close_dialog()
                st.rerun()


@st.dialog("Calendula", width="small", on_dismiss=close_dialog)
def delete_dialog(backend, identifier, labels, language):
    st.subheader(labels["delete_title"])
    st.caption(labels["delete_info"])
    yes, no = st.columns(2)
    if yes.button(labels["delete"], type="primary", use_container_width=True, key="confirm_delete"):
        try:
            backend.store.delete(identifier)
            chats = backend.store.list_chats(include_empty=False)
            set_active(chats[0]["id"] if chats else None)
            st.rerun()
        except BusyChatError:
            st.info(labels["busy"])
    if no.button(labels["cancel"], use_container_width=True):
        close_dialog()
        st.rerun()


def sidebar(backend, labels, language):
    with st.sidebar:
        with st.container(key="sidebar_shell", gap=None):
            with st.container(key="sidebar_brand"):
                st.markdown(f'<div class="cal-brand">{emblem()}<div><div class="cal-wordmark">CALENDULA</div></div></div>', unsafe_allow_html=True)
            with st.container(key="sidebar_actions", gap="small"):
                st.button(labels["new"], icon=":material/add:", type="primary", use_container_width=True,
                          on_click=new_conversation, args=(backend, language), key="new_chat")
                if hasattr(backend.store, "set_local_model"):
                    selected_chat = current_chat(backend, language)
                    mode_key = "all_cloud_" + str(selected_chat["id"] or "draft_" + str(st.session_state.get("draft_version", 0)))
                    all_cloud = st.toggle(labels["all_cloud"], value=not selected_chat.get("use_local_model", True),
                                          help=labels["all_cloud_hint"], key=mode_key,
                                          on_change=change_cloud_mode,
                                          args=(backend, selected_chat["id"], mode_key))
                    st.caption(labels["all_cloud_active"] if all_cloud else labels["routing_policy"])
                else:
                    st.caption(labels["routing_policy"])
                query = st.text_input(labels["search"], placeholder=labels["search"], icon=":material/search:",
                                      key="chat_search", label_visibility="collapsed")
            # Widget values are updated before the rerun, so the archive switch
            # can live below the list while filtering it in this same render.
            archived = bool(st.session_state.get("show_archived", False))
            chats = backend.store.list_chats(query or "", archived, include_empty=False)
            heading = labels["search_results"] if query else labels["archive"] if archived else labels["conversations"]
            st.markdown(f'<div class="cal-sidebar-heading" role="heading" aria-level="2"><span>{escape(heading)}</span><span class="cal-sidebar-count" aria-label="{len(chats)}">{len(chats)}</span></div>', unsafe_allow_html=True)
            with st.container(key="sidebar_list", gap="small"):
                timezone_here = ZoneInfo("Asia/Tehran")
                today = datetime.now(timezone_here).date()
                groups = {name: [] for name in ("pinned", "today", "earlier")}
                for chat in chats:
                    day = datetime.fromisoformat(chat["updated_at"]).astimezone(timezone_here).date()
                    group = "pinned" if chat["pinned"] else "today" if day == today else "earlier"
                    groups[group].append(chat)
                for group, rows in groups.items():
                    if not rows:
                        continue
                    with st.container(key=f"sidebar_group_{group}", gap=None):
                        st.markdown(f'<div class="cal-sidebar-label">{escape(labels[group])}</div>', unsafe_allow_html=True)
                        for chat in rows:
                            active = chat["id"] == st.session_state.active_chat
                            st.button(display_title(chat, labels), icon=":material/push_pin:" if chat["pinned"] else None,
                                      type="secondary" if active else "tertiary", use_container_width=True,
                                      key=f"chat_{chat['id']}", on_click=set_active, args=(chat["id"],))
                if not chats:
                    title = labels["none"] if query else labels["archive_empty"] if archived else labels["empty_chats"]
                    hint = labels["search_hint"] if query else "" if archived else labels["empty_chats_sub"]
                    st.markdown(f'<div class="cal-sidebar-empty"><p>{escape(title)}</p><small>{escape(hint)}</small></div>', unsafe_allow_html=True)
            with st.container(key="sidebar_footer", gap=None):
                st.toggle(labels["archive"], key="show_archived")
                st.markdown(f'<div class="cal-sidebar-note">{escape(labels["local"])}</div>', unsafe_allow_html=True)


def manage_menu(backend, chat, labels, language):
    with st.popover(labels["menu"], icon=":material/more_horiz:", width=40):
        with st.container(key="conversation_menu", gap="small"):
            if st.button(labels["rename"], icon=":material/edit:", use_container_width=True):
                st.session_state.manage_dialog = ("rename", chat["id"])
            if st.button(labels["unpin"] if chat["pinned"] else labels["pin"], icon=":material/keep:", use_container_width=True):
                backend.store.set_flag(chat["id"], "pinned", not chat["pinned"])
                st.rerun()
            if st.button(labels["restore"] if chat["archived"] else labels["archive_action"], icon=":material/archive:", use_container_width=True):
                backend.store.set_flag(chat["id"], "archived", not chat["archived"])
                st.rerun()
            st.markdown('<div class="cal-menu-divider"></div>', unsafe_allow_html=True)
            st.download_button(labels["export"] + " · Markdown", backend.store.export(chat["id"]),
                               file_name="calendula_conversation.md", mime="text/markdown", icon=":material/download:", use_container_width=True, on_click="ignore")
            st.download_button(labels["export"] + " · JSON", backend.store.export(chat["id"], "json"),
                               file_name="calendula_conversation.json", mime="application/json", use_container_width=True, on_click="ignore")
            st.markdown('<div class="cal-menu-divider"></div>', unsafe_allow_html=True)
            if st.button(labels["delete"], icon=":material/delete:", use_container_width=True,
                         disabled=backend.store.pending(chat["id"]) is not None):
                st.session_state.manage_dialog = ("delete", chat["id"])


def files(backend, message, labels):
    artifacts = backend.artifacts(message["id"])
    if not artifacts:
        return
    if "illustration" in artifacts:
        st.image(str(artifacts["illustration"]), caption=labels["image_caption"], width="stretch")
    with st.expander(labels["files"], expanded=False, icon=":material/description:"):
        columns = st.columns(min(3, len(artifacts)), gap="small")
        for index, (kind, path) in enumerate(artifacts.items()):
            column = columns[index % len(columns)]
            column.download_button(labels[kind], path.read_bytes(), file_name=path.name,
                                   mime={"drawing": "image/svg+xml", "report": "text/markdown",
                                         "illustration": {".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp"}.get(path.suffix)}.get(kind, "application/json"),
                                   key=f"file_{message['id']}_{kind}", use_container_width=True, on_click="ignore")
        if "drawing" in artifacts:
            st.image(artifacts["drawing"].read_text(encoding="utf-8"), width="stretch")


def thinking_markup(label):
    """Transmit the original Morse lines without changing their LTR order."""
    rows = []
    for row, line in enumerate(THINKING_LINES):
        symbols, beat = [], 0
        for char in line:
            if char == " ":
                symbols.append('<span class="cal-signal-gap"> </span>')
                # A letter break is three units, including the trailing unit.
                beat += 2
            else:
                kind = "dash" if char == "-" else "dot"
                symbols.append(f'<span class="cal-signal-char cal-signal-{kind}" '
                               f'style="--beat:{beat}">{char}</span>')
                # Dashes stay lit for three Morse units; dots for one.
                beat += (3 if char == "-" else 1) + 1
        rows.append(f'<div class="cal-signal-row" style="--lane:{row}">'
                    + "".join(symbols) + '</div>')
    return ('<div class="cal-thinking">'
            '<div class="cal-signal" aria-hidden="true" dir="ltr">'
            '<div class="cal-signal-source"><span></span></div>'
            '<div class="cal-signal-lanes">' + "".join(rows) + '</div></div>'
            f'<div class="cal-status" role="status" aria-live="polite" aria-atomic="true">'
            f'{escape(label)}</div></div>')


def response_segments(text):
    """Do not expose incomplete equations, tables or code during the typing effect."""
    yield from markdown_segments(prepare_markdown(text))


def type_response(text):
    parts = list(response_segments(text))
    delay = min(.024, 2.2 / max(1, len(parts)))
    for part in parts:
        yield part
        time.sleep(delay)


@st.fragment(run_every=1)
def pending_response(backend, chat_id, message_id, labels):
    message = backend.store.message(message_id)
    if not message or message["status"] != "pending":
        st.rerun(scope="app")
    with st.chat_message("assistant", avatar=":material/local_florist:"):
        label = labels.get(message["stage"], labels["reading"])
        if message["stage"] == "queued":
            position = backend.store.queue_position(message_id)
            if position is not None:
                label = labels["queue_position"].format(position=position)
        direction = text_direction(label)
        st.markdown(f'<span class="cal-direction cal-{direction}"></span>', unsafe_allow_html=True)
        st.markdown(thinking_markup(label), unsafe_allow_html=True)


def conversation(backend, chat, labels):
    messages = backend.store.messages(chat["id"])
    fresh = st.session_state.setdefault("fresh_messages", set())
    for message in messages:
        if message["status"] == "pending":
            continue
        animate = message["id"] in fresh
        # Consume before drawing: interrupted reruns must never replay the answer.
        fresh.discard(message["id"])
        with st.chat_message(message["role"], avatar=":material/local_florist:" if message["role"] == "assistant" else ":material/person:"):
            motion = ("cal-fresh-answer" if message["role"] == "assistant" else "cal-fresh-user") if animate else ""
            direction = text_direction(prose_for_direction(message["content"]))
            st.markdown(f'<span class="cal-direction cal-{direction} cal-role-{message["role"]} {motion}"></span>', unsafe_allow_html=True)
            if message["status"] == "error":
                st.error(message["content"], icon=":material/error_outline:")
            elif message["status"] == "cancelled":
                st.caption(message["content"])
            elif animate and message["role"] == "assistant":
                st.write_stream(type_response(message["content"]))
            else:
                st.markdown(prepare_markdown(message["content"]))
            if message["role"] == "assistant":
                files(backend, message, labels)
    pending = backend.store.pending(chat["id"])
    if pending:
        pending_response(backend, chat["id"], pending["id"], labels)
    anchor_id = "cal-chat-end-" + chat["id"]
    st.markdown(f'<span id="{anchor_id}" aria-hidden="true"></span>', unsafe_allow_html=True)
    if st.session_state.get("last_scrolled_chat") != chat["id"]:
        st.session_state.last_scrolled_chat = chat["id"]
        components.html(latest_message_scroll_script(anchor_id), height=0, width=0, scrolling=False)


def empty_page(backend, chat, labels, language):
    with st.container(key="welcome"):
        st.markdown(f'<div class="cal-hero">{emblem("large")}<div class="cal-hero-wordmark">CALENDULA</div><h1>{escape(labels["hero"])}</h1><p>{escape(labels["intro"])}</p></div>', unsafe_allow_html=True)
        icons = {"design": "architecture", "thermal": "thermostat", "learn": "lightbulb"}
        with st.container(key="starter_grid", horizontal=True, gap="small"):
            for kind in ("design", "thermal", "learn"):
                with st.container(key=f"starter_{kind}"):
                    if st.button(labels[kind], icon=f":material/{icons[kind]}:", type="tertiary", use_container_width=True,
                                 key=f"start_{kind}", disabled=bool(chat["archived"])):
                        send(backend, chat["id"], STARTERS[kind], language)
                    st.caption(labels[kind + "_sub"])
        st.markdown('<div class="cal-empty-foot">A LITTLE CLARITY. A BETTER DESIGN.</div>', unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="Calendula · Design workspace", page_icon=str(LOGO), layout="wide", initial_sidebar_state="auto")
    language = "en" if st.session_state.get("locale", "FA") == "EN" else "fa"
    labels = COPY[language]
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = st.query_params.get("theme", "light") == "dark"
    dark = st.session_state.dark_mode
    css(language, dark)
    revision = ((ROOT / "server.py").stat().st_mtime_ns, (ROOT / "app.py").stat().st_mtime_ns)
    backend = service(os.getenv("CALENDULA_DATA_DIR", str(DEFAULT_DATA_DIR)), revision)
    if "active_chat" not in st.session_state:
        new_conversation(backend, language)
    chat = current_chat(backend, language)
    sidebar(backend, labels, language)
    # Sidebar callbacks can select a different conversation in this same rerun.
    chat = current_chat(backend, language)
    with st.container(key="workspace_header", horizontal=True, vertical_alignment="center"):
        with st.container(key="workspace_title"):
            title = escape(display_title(chat, labels))
            st.markdown(f'<div class="cal-header"><div class="cal-header-title" dir="auto" title="{title}">{title}</div><div class="cal-header-sub">{escape(labels["workspace"])}</div></div>', unsafe_allow_html=True)
        with st.container(key="workspace_actions", horizontal=True, width=200 if chat["id"] else 152,
                          vertical_alignment="center", gap="small"):
            with st.container(key="workspace_language", width=104):
                st.radio("Language", ["FA", "EN"], index=0, key="locale", horizontal=True, label_visibility="collapsed")
            theme_help = ("حالت روشن" if dark else "حالت تاریک") if language == "fa" else ("Light mode" if dark else "Dark mode")
            st.button(theme_help, icon=":material/light_mode:" if dark else ":material/dark_mode:",
                      key="theme_button", on_click=toggle_theme, width=40)
            if chat["id"]:
                manage_menu(backend, chat, labels, language)
    if chat["archived"]:
        st.info(labels["archived_notice"])
    if not chat["id"]:
        empty_page(backend, chat, labels, language)
    else:
        conversation(backend, chat, labels)
    pending = backend.store.pending(chat["id"]) if chat["id"] else None
    # The pinned Streamlit version exposes its native bottom region here. Keeping
    # both controls in one positioned container avoids viewport/sidebar offsets.
    with st._bottom:
        with st.container(key="composer_shell"):
            composer_key = "composer_" + str(chat["id"] or st.session_state.get("draft_version", 0))
            prompt = st.chat_input(labels["placeholder"], max_chars=12000, key=composer_key,
                                   disabled=bool(chat["archived"] or pending))
            if pending:
                st.button(labels["stop"], icon=":material/stop:", key="stop_operation",
                          on_click=stop_response, args=(backend, chat["id"], pending["id"]))
    if prompt:
        send(backend, chat["id"], prompt, language)
    dialog = st.session_state.get("manage_dialog")
    if dialog:
        if dialog[0] == "rename":
            rename_dialog(backend, dialog[1], labels)
        else:
            delete_dialog(backend, dialog[1], labels, language)


if __name__ == "__main__":
    main()
