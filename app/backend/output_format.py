"""Conservative presentation cleanup; never rewrites or verifies generated code."""
import re

def normalize_answer(prompt, answer, *, clarification=False):
    instruction=prompt.split('SOURCE:',1)[0]
    raw_code=re.search(r'\b(?:return|output|respond with|give)\s+(?:only\s+(?:the\s+)?(?:raw\s+)?code|(?:the\s+)?(?:raw\s+)?code\s+only)\b',instruction,re.I)
    fenced=re.fullmatch(r'```[A-Za-z0-9_+.-]*\s*\n([^`]*(?:`(?!``)[^`]*)*)\n```',answer.strip())
    if raw_code and fenced and fenced.group(1).strip():
        return fenced.group(1).strip(), 'removed_single_outer_code_fence'
    if clarification:
        cleaned=clarification_question(answer)
        if cleaned is not None and cleaned!=answer:
            return cleaned, 'formatted_clarification_question'
    return answer, None


def clarification_question(answer):
    """Keep the generated question or change a narrow polite request to one.

    Only missing-context responses without history use this. Unknown preambles,
    cautions, refusals, substantive text and multiple questions are preserved.
    """
    text=answer.strip()
    if text.count('?')>1:return None
    ack=r"(?:Sure|Of course|Happy to help|Absolutely|Certainly|Okay|Yes)"
    text=re.sub(r"^"+ack+r"(?:\s*[,.!\u2014\u2013-]\s*)+",'',text,flags=re.I).strip()
    question=re.search(r"\b(?:What|Which|How|Could you|Can you)\b[^?]+\?$",text)
    if question:
        prefix=text[:question.start()].strip(' \n\r.!,-\u2014\u2013')
        # A closed grammar of acknowledgements and missing-input statements.
        need=r"(?:to know (?:what|which|the)\b[^.!?]*|a bit more context|more context|(?:the |your )?(?:options|choices|text|draft|passage|email|item|context|details|situation(?: details)?|criteria|requirements)\b[^.!?]*)"
        harmless=r"(?:I can (?:help(?: choose| you choose| with that)?|recommend(?: one)?|compare(?: them)?)(?:,? but I need (?P<needed>"+need+r"))?|I need (?P<needed_only>"+need+r"))"
        match=re.fullmatch(harmless,prefix,re.I)
        if re.search(r"\b(?:danger|unsafe|warning|cannot|can't|medical|legal)\b",prefix,re.I):return None
        if not prefix:return question.group(0)
        if match:
            body=question.group(0)
            # A pronoun-only question loses its object when the preamble is
            # removed. Ask for the missing object already named by the model.
            if re.fullmatch(r"What (?:are they|is it|are those)\?",body,re.I):
                obj=match['needed'] or match['needed_only']
                if obj and re.match(r"(?:the |your )?(?:options|choices|text|draft|passage|email|item|context|details|situation(?: details)?|criteria|requirements)\b",obj,re.I):
                    return 'Could you provide '+re.sub(r"\s+first$",'',obj)+'?'
                return None
            return body
    # Grammar-only conversion; retain the provider's requested object verbatim.
    imperative=re.fullmatch(r"(?:please\s+)?(paste|provide|share|send(?: me)?)\s+((?:the|your)\s+(?:options|choices|text|draft|passage|email|item)\b[^.!?]*)[.!?]?",text,re.I)
    if imperative:return 'Could you '+imperative[1].lower()+' '+imperative[2].rstrip()+'?'
    return None
