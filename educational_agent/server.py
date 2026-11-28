"""Readable JSON chat store and one FIFO worker, compatible with the full UI.

Production uses SQLite and child processes; this is a single-process teaching store.
"""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from threading import Event, RLock
from uuid import uuid4

from he_agent.agent_worker import run_agent
from he_agent.conversation_memory import latest_case
from he_agent.sumruzer import recent_context

ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = ROOT / 'output' / 'chats'
ARTIFACT_FILES = {'intake': 'temp.json', 'calculation': 'calculation_result.json',
                  'report': 'calculation_report.md', 'drawing': 'preliminary_design.svg'}


def now():
    return datetime.now(timezone.utc).isoformat()


def detect_language(text, fallback='fa'):
    return 'fa' if re.search(r'[\u0600-\u06ff]', text) else 'en' if re.search('[A-Za-z]', text) else fallback


def text_direction(text):
    prose = re.sub(r'```[\s\S]*?```|`[^`]*`|https?://\S+', '', text)
    first = next((c for c in prose if c.isalpha()), '')
    return 'rtl' if first and '\u0600' <= first <= '\u06ff' else 'ltr'


class BusyChatError(ValueError):
    pass


class ChatStore:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / 'chats.json'
        self.lock = RLock()
        self.data = json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else {'chats': {}, 'messages': {}}
        # A teaching worker cannot resume a request after a process restart.
        for row in self.data['messages'].values():
            if row['status'] == 'pending':
                row.update(status='error', content='Interrupted by application restart. Please send again.')
        self.save()

    def save(self):
        with self.lock:
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding='utf-8')
            temp.replace(self.path)

    def new_chat(self, language='fa', title=None):
        with self.lock:
            key = uuid4().hex
            self.data['chats'][key] = dict(id=key, title=title or 'New conversation', auto_title=not bool(title),
                language=language, pinned=False, archived=False, created_at=now(), updated_at=now(), use_local_model=True)
            self.save()
            return key

    def chat(self, key):
        with self.lock:
            return deepcopy(self.data['chats'][key])

    def messages(self, key):
        with self.lock:
            return deepcopy([m for m in self.data['messages'].values() if m['chat_id'] == key])

    def message(self, key):
        with self.lock:
            return deepcopy(self.data['messages'].get(key))

    def has_messages(self, key):
        return bool(self.messages(key))

    def pending(self, key):
        return next((m for m in self.messages(key) if m['status'] == 'pending'), None)

    def list_chats(self, query='', archived=False, *, include_empty=True):
        with self.lock:
            rows = [deepcopy(c) for c in self.data['chats'].values()
                    if c['archived'] == archived and query.casefold() in c['title'].casefold()
                    and (include_empty or self.has_messages(c['id']))]
            return sorted(rows, key=lambda c: (c['pinned'], c['updated_at']), reverse=True)

    def update_chat(self, key, **changes):
        with self.lock:
            self.data['chats'][key].update(**changes, updated_at=now())
            self.save()

    def rename(self, key, title):
        if not title.strip():
            raise ValueError('A title is required.')
        self.update_chat(key, title=title.strip()[:120], auto_title=False)

    def set_local_model(self, key, enabled):
        self.update_chat(key, use_local_model=bool(enabled))

    def set_flag(self, key, flag, value):
        if flag not in ('pinned', 'archived'):
            raise ValueError('Unknown flag.')
        self.update_chat(key, **{flag: bool(value)})

    def delete(self, key):
        with self.lock:
            if self.pending(key):
                raise BusyChatError('Stop the response before deleting this conversation.')
            self.data['chats'].pop(key)
            self.data['messages'] = {k: m for k, m in self.data['messages'].items() if m['chat_id'] != key}
            self.save()  # Artifact folders intentionally remain available on disk.

    def queue_position(self, key):
        with self.lock:
            ids = [m['id'] for m in self.data['messages'].values() if m['status'] == 'pending']
            return ids.index(key) + 1 if key in ids else None

    def stage(self, key, name):
        with self.lock:
            row = self.data['messages'].get(key)
            if row and row['status'] == 'pending':
                row['stage'] = name
                self.save()

    def finish(self, key, content, status='complete'):
        with self.lock:
            row = self.data['messages'].get(key)
            if row and row['status'] == 'pending':
                row.update(status=status, content=content)
                self.data['chats'][row['chat_id']]['updated_at'] = now()
                self.save()

    def export(self, key, format='markdown'):
        rows = self.messages(key)
        if format == 'json':
            return json.dumps({'chat': self.chat(key), 'messages': rows}, ensure_ascii=False, indent=2)
        return '\n\n'.join('## ' + r['role'] + '\n\n' + r['content'] for r in rows)


class ChatService:
    def __init__(self, directory=DEFAULT_DATA_DIR):
        self.store = ChatStore(directory)
        self.lock = self.store.lock
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.events, self.futures = {}, {}
        self._closed = False

    def submit(self, chat_id, prompt, language=None, *, use_local_model=None):
        if not prompt.strip():
            raise ValueError('An empty prompt cannot be submitted.')
        language = language or detect_language(prompt)
        with self.lock:
            if self._closed:
                raise ValueError('The service has stopped.')
            if chat_id and self.store.pending(chat_id):
                raise BusyChatError('A response is already pending.')
            if chat_id and self.store.chat(chat_id)['archived']:
                raise ValueError('Restore the conversation before sending a message.')
            chat_id = chat_id or self.store.new_chat(language)
            chat = self.store.data['chats'][chat_id]
            if not self.store.has_messages(chat_id):
                chat['title'] = prompt[:60]
            if use_local_model is not None:
                chat['use_local_model'] = bool(use_local_model)
            run_id = uuid4().hex
            for role, content, status in [('user', prompt, 'complete'), ('assistant', '', 'pending')]:
                key = uuid4().hex
                self.store.data['messages'][key] = dict(id=key, chat_id=chat_id, role=role, content=content,
                    status=status, stage='queued', language=language, run_id=run_id, created_at=now())
            chat['updated_at'] = now()
            self.store.save()
            row = self.store.message(key)
            event = self.events[key] = Event()
            self.futures[key] = self.executor.submit(self._run, row, event)
            return key

    def _run(self, message, event):
        key, chat_id = message['id'], message['chat_id']
        try:
            if event.is_set():
                return
            self.store.stage(key, 'reading')
            # Exclude later turns; isolate history and saved case to this chat.
            rows = self.store.messages(chat_id)
            rows = rows[:next(i for i, r in enumerate(rows) if r['id'] == key)]
            answer = run_agent(recent_context(rows), self.run_directory(message), message['language'],
                lambda name: self.store.stage(key, name), self.store.chat(chat_id)['use_local_model'],
                latest_case(rows, self.run_directory), event.is_set)
            if not event.is_set():
                self.store.finish(key, answer)
        except Exception as error:
            # Do not surface provider payloads or secrets through the UI.
            detail = str(error) if isinstance(error, (ValueError, KeyError)) else 'Check .env, model connection and input data.'
            self.store.finish(key, type(error).__name__ + ': ' + detail, 'error')
        finally:
            with self.lock:
                self.events.pop(key, None)
                self.futures.pop(key, None)

    def cancel(self, chat_id, message_id=None):
        with self.lock:
            row = self.store.pending(chat_id)
            if not row or message_id and row['id'] != message_id:
                return False
            key = row['id']
            self.events[key].set()
            self.store.finish(key, 'Stopped. A running network call may finish in the background.', 'cancelled')
            # A running thread stops cooperatively; it cannot be force-killed.
            return True

    def run_directory(self, message):
        # IDs originate in this service; validate before building a filesystem path.
        for name in ('chat_id', 'run_id'):
            if not re.fullmatch('[a-f0-9]{32}', message[name]):
                raise ValueError('Invalid run identifier.')
        return self.store.directory/'runs'/message['chat_id']/message['run_id']

    def artifacts(self, message_id):
        row = self.store.message(message_id)
        if not row or row['role'] != 'assistant' or row['status'] != 'complete':
            return {}
        folder = self.run_directory(row)
        found = {k: folder/v for k, v in ARTIFACT_FILES.items() if (folder/v).is_file()}
        status = folder/'image_status.json'
        if status.is_file():
            data = json.loads(status.read_text(encoding='utf-8'))
            name = data.get('filename', '')
            if data.get('status') == 'generated' and re.fullmatch(r'exchanger_[a-f0-9]{32}\.(png|jpg|webp)', name):
                if (folder/name).is_file():
                    found['illustration'] = folder/name
        return found

    def close(self):
        self._closed = True
        self.executor.shutdown(wait=True)


def launch():
    subprocess.run([sys.executable, '-m', 'streamlit', 'run', str(ROOT/'ui.py'),
                    '--server.address=127.0.0.1', '--server.port=8501',
                    '--browser.gatherUsageStats=false'], cwd=ROOT, check=True)


if __name__ == '__main__':
    launch()
