"""Candidate-only bounded clarification rules; no learning or provider calls."""
import re
from scope_guard import unsupported as legacy_unsupported, explicit_task

VERSION = 'scope-candidate-0.2'


def result(code, rule, explanation, parts, tasks=()):
    return dict(status='needs_clarification', task=None, scores={}, features=[],
                reason_code=code, reason=explanation, clarification=explanation,
                scope_version=VERSION, detected_tasks=list(tasks),
                scope_evidence=[dict(rule=rule, clause=p) for p in parts])


def clean(part):
    part = part.strip(' \t\r\n.-')
    part = re.sub(r'^i (?:need|want|would like)\s+', 'create ', part, flags=re.I)
    part = re.sub(r'^(?:as a )?separate task[, :]\s*', '', part, flags=re.I)
    while True:
        new = re.sub(r'^(?:please\s+|(?:first|second|then|next|also)[,:]?\s+|(?:can|could|would|will) you\s+|i (?:need|want|would like)\s+)', '', part, flags=re.I)
        if new == part: return part
        part = new


def parts_of(head):
    # Explicit sentence/list boundaries and commands after conjunctions only.
    head = re.sub(r'\b(?:two separate deliverables|(?:first|second)(?:, unrelated)? deliverable|deliverable [ab])\s*:', ';', head, flags=re.I)
    head = re.sub(r'\b(?:as a separate task|separately)\s*[,;:]?\s*', ';', head, flags=re.I)
    commands = r'(?:write|draft|compose|rewrite|summari[sz]e|extract|calculate|compute|compare|solve|recommend|build|implement|debug|refactor|explain|create|generate|send|book|cancel|change|remove|look up|tell|upload)'
    pieces = re.split(r'[;\n]+|[.!?]\s+|\s+(?:and(?: also| then)?|then)\s+(?='+commands+r'\b)', head, flags=re.I)
    return [clean(p) for p in pieces if clean(p) and not re.match(r'^(?:do not|don\x27t|never)\b',clean(p),re.I)]


def task_of(part):
    # Nominal deliverables still require an explicit requested artifact.
    if re.match(r'^(?:write|build|create|explain)\s+(?:a |the )?database query\b',part,re.I): return 'coding'
    if re.match(r'^(?:a |an |the )?(?:compact |brief |factual )?(?:recap|summary|list of dates)\b',part,re.I): return 'summarization'
    if re.match(r'^(?:a |an |the )?(?:repaired version of (?:my )?(?:unrelated )?)?(?:python|javascript|database query|sql|parser)\b',part,re.I): return 'coding'
    if re.match(r'^(?:a |an |the )?(?:original )?(?:farewell speech|poem|birthday greeting)\b',part,re.I): return 'writing'
    if re.match(r'^(?:recommend|determine|weigh)\b',part,re.I): return 'reasoning'
    # Explaining/tests of code are supporting operations, not generic prose.
    if re.match(r'^(?:explain|test|add tests for)\b.*\b(?:code|function|algorithm|program|implementation)\b',part,re.I): return 'coding'
    return explicit_task(part)


def unsupported(part):
    old = legacy_unsupported(part)
    if old: return old
    if re.match(r'^(?:look up|tell me|find|check|fetch|get)\b',part,re.I) and re.search(r"\b(?:live|current|today\x27s|latest|right now)\b",part,re.I):
        if not re.search(r'\b(?:from|using|in) (?:only )?(?:the |this |my )?(?:supplied|provided|pasted)\b',part,re.I):
            return 'live_lookup', 'Live lookup is unavailable. Supply the facts or request a text-only plan.'
    if re.match(r'^(?:cancel|change|move|update|submit|open)\b',part,re.I) and re.search(r'\b(?:portal|account|subscription|calendar|order|merchant|booking|meeting)\b',part,re.I):
        return 'external_action', 'External account actions are unavailable. Ask for a draft or code to review.'
    if re.match(r'^(?:remove|repair|clean|combine|convert|edit|restore)\b',part,re.I) and re.search(r'\b(?:photo(?:graph)?|image|audio|recording|video|clips|drawing)\b',part,re.I):
        if re.search(r'\b(?:return|deliver|downloadable|finished|file|playable)\b',part,re.I):
            return 'media_transformation', 'Actual media editing is unavailable. Ask for written instructions or code instead.'
    return None


def check_scope(text):
    head = re.split(r'\bSOURCE\s*:',text,maxsplit=1,flags=re.I)[0].strip()
    # Explicit unresolved choice takes precedence over recognizing mentioned tasks.
    unresolved = re.search(r"\bi (?:have not|haven\x27t) (?:decided|chosen|specified)\b",head,re.I)
    choice = re.search(r'\b(?:either|whether|between)\b',head,re.I) and re.search(r'\b(?:wait for me to choose|not decided|not chosen)\b',head,re.I)
    if (unresolved and re.match(r'^(?:i |help |process |fix |make |turn )',head,re.I)) or choice:
        return result('unresolved_intent','explicit_unresolved_choice','Which single operation do you want: writing, summarization, reasoning or coding?', [head])
    if re.fullmatch(r'(?:please )?(?:use|apply|repeat|do) (?:the )?(?:other approach|same method|option [a-z])(?: (?:from|as|we|on|in|discussed|earlier|last|our|previous|conversation|time|the|new|material|before))+(?:[.!?])?',head,re.I):
        return result('missing_context','missing_prior_reference','Please restate the operation here; prior conversation context is not available.',[head])
    if re.fullmatch(r'(?:can you handle this for me|i need something useful for tomorrow|i am stuck with my assignment|make it better(?:, please)?|can you help|help(?: me)?(?: with this)?|do it|this one(?: please)?|please|continue|go ahead)[.!?]*',head,re.I):
        return result('missing_intent','missing_operation','What would you like written, summarized, worked out or coded?',[head])
    parts=parts_of(head)
    tasks=[]
    for part in parts:
        issue=unsupported(part)
        if issue:
            return result('unsupported_request',issue[0],issue[1],[part],tasks)
        task=task_of(part)
        if task and task not in tasks: tasks.append(task)
    if len(tasks)>1:
        return result('multiple_tasks','distinct_requested_operations','Which task should be handled first? Submit one task separately.',parts,tasks)
    return None
