"""Exact case is per chat; never blend it into a new input."""
def latest_case(rows, run_directory):
    import json
    for row in reversed(rows):
        if row['role'] == 'assistant' and row['status'] == 'complete':
            path = run_directory(row) / 'calculation_result.json'
            if path.is_file():
                return json.loads(path.read_text(encoding='utf-8'))
    return None
