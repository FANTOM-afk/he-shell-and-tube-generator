"""Minimal terminal interface, using the same teaching pipeline as the UI."""
import json
import sys
from pathlib import Path
from uuid import uuid4
from app import ask_agent

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    history, case = [], None
    while True:
        text = input('you (/demo, /clear, /exit): ').strip()
        if text == '/exit':
            break
        if text == '/clear':
            history, case = [], None
            continue
        if not text:
            continue
        folder = Path(__file__).parent/'output/cli'/uuid4().hex
        try:
            answer = ask_agent(history + [{'role':'user','content':text}], folder, case=case)
            print(answer)
            history += [{'role':'user','content':text}, {'role':'assistant','content':answer}]
            history = history[-8:]
            path = folder/'calculation_result.json'
            if path.is_file():
                case = json.loads(path.read_text(encoding='utf-8'))
        except Exception as error:
            print('Request failed:', type(error).__name__, '(check input and model settings)')

if __name__ == '__main__':
    main()
