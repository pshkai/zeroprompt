"""Sanitized provider errors and bounded Retry-After interpretation."""
import json, math, time
from email.utils import parsedate_to_datetime

class ProviderError(Exception):
    def __init__(self,message,*,status=None,retry_after=None,retryable=False):
        super().__init__(message)
        self.status=status;self.retry_after=retry_after;self.retryable=retryable

def retry_delay(value,now=None):
    if value is None:return None
    try:
        delay=float(value)
    except (ValueError,TypeError):
        try:delay=parsedate_to_datetime(value).timestamp()-(time.time() if now is None else now)
        except (ValueError,TypeError,OverflowError):return None
    return max(0,delay) if math.isfinite(delay) else None

def http_error(error,provider):
    # Never expose or persist provider response bodies, which may contain IDs.
    try:
        try:payload=json.loads(error.read(16384))
        except (ValueError,OSError):payload={}
        info=payload.get('error',{}) if isinstance(payload,dict) else {}
        text=json.dumps(info).lower()
        quota=any(term in text for term in ('insufficient_quota','credit_balance_exhausted','organization_usage_limit_exceeded','billing','insufficient credit','spending limit','monthly limit','quota exceeded','out of credits'))
        transient=error.code==429 and not quota and (provider=='OpenRouter' or any(term in text for term in ('rate_limit','rate limit','slow_down')))
        delay=retry_delay(error.headers.get('Retry-After') if error.headers else None)
        message=f'{provider} returned HTTP {error.code}.'
        if quota:message+=' Account credit or quota requires attention; automatic retry is disabled.'
        elif transient:message+=' Temporary rate limit.'
        else:message+=' Check provider access and availability.'
        return ProviderError(message,status=error.code,retry_after=delay,retryable=transient)
    finally:error.close()
