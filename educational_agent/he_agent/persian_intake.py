"""Preserve original evidence; live model reads Persian directly here."""
from he_agent.source_evidence import verify

def confirmed_intake(original, extracted):
    facts = extracted['facts']
    if not isinstance(facts, list):
        raise ValueError('Expected a list of extracted facts.')
    verify(original, facts)
    return facts

# Production: index source -> protected translation -> extract -> compare.
# This teaching version omits protected translation and its repair loops.
