"""Conservative presentation cleanup; never rewrites or verifies generated code."""
import re

def normalize_answer(prompt, answer):
    instruction=prompt.split('SOURCE:',1)[0]
    raw_code=re.search(r'\b(?:return|output|respond with|give)\s+(?:only\s+(?:the\s+)?(?:raw\s+)?code|(?:the\s+)?(?:raw\s+)?code\s+only)\b',instruction,re.I)
    fenced=re.fullmatch(r'```[A-Za-z0-9_+.-]*\s*\n([^`]*(?:`(?!``)[^`]*)*)\n```',answer.strip())
    if raw_code and fenced and fenced.group(1).strip():
        return fenced.group(1).strip(), 'removed_single_outer_code_fence'
    return answer, None
