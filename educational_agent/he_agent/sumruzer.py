"""Context selection sketch. This is a window, NOT a model summary."""
def recent_context(rows, limit=8):
    completed = [r for r in rows if r['status'] == 'complete']
    return [{'role': r['role'], 'content': r['content']} for r in completed[-limit:]]

# Production has independent rolling cloud summaries per chat.
# Add that here without replacing the exact numerical case memory.
