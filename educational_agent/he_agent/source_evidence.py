"""Minimal literal-evidence check; the production verifier is richer."""
import unicodedata

def normalize(text):
    text = unicodedata.normalize('NFKC', text)
    return ''.join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in text)

def verify(source, facts):
    for fact in facts:
        quote = fact.get('source_quote', '')
        token = fact.get('source_value', '')
        if not isinstance(quote, str) or not quote or quote not in source:
            raise ValueError('Every fact needs a verbatim source_quote.')
        if not isinstance(token, str) or not token or normalize(token) not in normalize(quote):
            raise ValueError('The source number is missing from its quotation.')
        try:
            if float(normalize(token)) != fact['value']:
                raise ValueError('Extracted value differs from the source token.')
        except (TypeError, ValueError):
            raise ValueError('Source token must be a numeric literal matching the value.') from None
    # Literal presence does NOT prove unit meaning or hot/cold assignment.
    # Extend with the production stream/unit/sentence verifier before real use.
