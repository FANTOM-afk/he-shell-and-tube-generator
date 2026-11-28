"""Bounded retries for transient failures, not completed calculations."""
import os
import time

def run_stage(operation, *, stage='', errors=(Exception,), on_retry=None):
    attempts = max(1, min(3, int(os.getenv('AGENT_STAGE_MAX_ATTEMPTS', '2'))))
    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except errors as error:
            status = getattr(error, 'status_code', None)
            if (attempt == attempts or isinstance(error, (ValueError, TypeError))
                    or isinstance(status, int) and status < 500 and status not in (408, 409, 429)):
                raise
            if on_retry:
                on_retry(attempt, attempts)
            time.sleep(0.25 * attempt)
