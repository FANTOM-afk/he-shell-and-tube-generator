"""Tiny explicit demo router; not the production cloud classifier."""
def classify(text):
    stripped = text.strip()
    if stripped.startswith('{'):
        return 'calculation'
    if stripped.lower() in ('/demo', 'demo', 'نمونه'):
        return 'demo'
    if any(word in stripped.lower() for word in ('explain', 'توضیح', 'ساده', 'فارسی')):
        return 'explanation'
    return 'chat'
