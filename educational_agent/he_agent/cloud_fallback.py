"""Small OpenAI-compatible cloud adapter; keys stay in the user's .env."""
import os
from openai import OpenAI
from he_agent.retry_policy import run_stage

class CloudFallbackError(RuntimeError):
    pass

def request_cloud_completion(messages, json_mode=False, max_tokens=1600, **options):
    key = os.getenv('GAPGPT_API_KEY', '').strip()
    if not key:
        raise CloudFallbackError('Set GAPGPT_API_KEY in .env to enable live/cloud features.')
    def request():
        with OpenAI(api_key=key, base_url=os.getenv('GAPGPT_BASE_URL'),
                    timeout=float(os.getenv('GAPGPT_FALLBACK_TIMEOUT', '60')), max_retries=0) as client:
            if json_mode:
                options['response_format'] = {'type': 'json_object'}
            return client.chat.completions.create(model=os.getenv('GAPGPT_FALLBACK_MODEL'),
                messages=messages, max_tokens=max_tokens, **options)
    return run_stage(request, stage='cloud', errors=(Exception,))
