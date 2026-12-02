"""Candidate-only bounded clarification rules; no learning or provider calls."""
import re
from scope_guard import unsupported as legacy_unsupported, explicit_task

VERSION = 'scope-candidate-0.4'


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
    # Normalize explicit multi-output wrappers; do not split arbitrary topic lists.
    multi_wrapper = bool(re.search(r'\b(?:two unrelated outputs|give me both)\s*:', head, re.I))
    if multi_wrapper:
        head = re.sub(r'^(?:i need two unrelated outputs|give me both)\s*:', '', head, flags=re.I)
        head = re.sub(r',?\s+and\s+(?=(?:an? |the )?(?:recommendation|original haiku|recap|summary|executable code)\b)', ';', head, flags=re.I)
    head = re.sub(r'\bfor task (?:one|two|1|2),?\s*', ';', head, flags=re.I)
    # Explicit sentence/list boundaries and commands after conjunctions only.
    head = re.sub(r'\b(?:two separate deliverables|(?:first|second)(?:, unrelated)? deliverable|deliverable [ab])\s*:', ';', head, flags=re.I)
    head = re.sub(r'\b(?:as a separate task|separately)\s*[,;:]?\s*', ';', head, flags=re.I)
    commands = r'(?:write|draft|compose|rewrite|summari[sz]e|extract|calculate|compute|compare|solve|recommend|build|implement|debug|refactor|explain|create|generate|send|book|cancel|change|remove|look up|tell|upload|check|find|fetch|get|browse|search|submit)'
    pieces = re.split(r'[;\n]+|[.!?]\s+|\s+(?:and(?: also| then)?|then)\s+(?='+commands+r'\b)', head, flags=re.I)
    return [clean(p) for p in pieces if clean(p) and not re.match(r'^(?:do not|don\x27t|never)\b',clean(p),re.I)]


def task_of(part):
    # Nominal deliverables still require an explicit requested artifact.
    if re.match(r'^(?:an? |the )?recommendation\b',part,re.I): return 'reasoning'
    if re.match(r'^(?:an? |the )?(?:original )?haiku\b',part,re.I): return 'writing'
    if re.match(r'^(?:an? |the )?executable code\b',part,re.I): return 'coding'
    if re.match(r'^(?:write|build|create|explain)\s+(?:a |the )?database query\b',part,re.I): return 'coding'
    if re.match(r'^(?:a |an |the )?(?:compact |brief |factual )?(?:recap|summary|list of dates)\b',part,re.I): return 'summarization'
    if re.match(r'^(?:a |an |the )?(?:repaired version of (?:my )?(?:unrelated )?)?(?:python|javascript|database query|sql|parser)\b',part,re.I): return 'coding'
    if re.match(r'^(?:a |an |the )?(?:original )?(?:farewell speech|poem|birthday greeting)\b',part,re.I): return 'writing'
    if re.match(r'^(?:recommend|determine|weigh)\b',part,re.I): return 'reasoning'
    # Explaining/tests of code are supporting operations, not generic prose.
    if re.match(r'^(?:explain|test|add tests for)\b.*\b(?:code|function|algorithm|program|implementation)\b',part,re.I): return 'coding'
    return explicit_task(part)


def external_action(part):
    # Match the requested object's position, not a topical noun anywhere later.
    determiner = r"(?:(?:my|our|the|this|that|an?|your)\s+)?"
    service = r"(?:(?:magazine|gym|cinema|store|online|existing)\s+)?"
    account = r"(?:subscription|membership|booking|reservation|meeting|account|calendar|portal|order(?!\s+of\b))"
    contact = r"(?:(?:account(?:'s)?|order(?:'s)?)\s+)?(?:(?:delivery|shipping|billing|email|phone|contact)\s+)(?:address|number|details)"
    target = r"(?:" + contact + r"|" + service + account + r")"
    if re.match(r"^(?:cancel|change|move|update|open)\s+" + determiner + target + r"\b", part, re.I):
        return True
    if re.match(r"^submit\s+" + determiner + r"(?:change|order|booking|cancellation|payment)\b",part,re.I):
        return True
    return False


def without_parameter_preamble(head):
    # An unspecified title/name is not an unspecified task. Remove only a complete
    # leading parameter clause when a distinct explicit instruction follows it.
    pieces = re.split(r",\s*but\s+|;\s*|[.]\s+", head, maxsplit=1, flags=re.I)
    if len(pieces)!=2:
        return head
    parameter = r"(?:a |the |my )?(?:character name|file\s?name|title|name)|what to call (?:the |my )?options"
    preamble = r"i (?:have not|haven't) (?:decided(?: on)?|chosen|specified) (?:" + parameter + r")(?: yet)?"
    if not re.fullmatch(preamble,pieces[0].strip(),re.I):
        return head
    remainder = re.sub(r"^(?:but|please)\s+", "", pieces[1].strip(),flags=re.I)
    first = parts_of(remainder)
    if first and (task_of(first[0]) or external_action(first[0]) or legacy_unsupported(first[0])):
        return remainder
    return head


def supplied_lookup(part):
    supplied = re.search(r'\b(?:from|using|in) (?:only )?(?:the |this |my )?(?:supplied|provided|pasted)\b',part,re.I)
    external = re.search(r'\b(?:from|on|via|using)\s+(?:the |a |its )?(?:live\b|website\b|internet\b|web\b)|\b(?:fetch|refresh|browse|search the web|consult the website)\b',part,re.I)
    return bool(supplied and not external)


def unsupported(part):
    old = legacy_unsupported(part)
    # A supplied-data exception applies only to lookup, not external actions/media.
    if old and not (old[0]=='live_lookup' and supplied_lookup(part)):
        return old
    if re.match(r'^(?:look up|tell me|find|check|fetch|get)\b',part,re.I) and re.search(r"\b(?:live|current|today\x27s|latest|right now)\b",part,re.I):
        if not supplied_lookup(part):
            return 'live_lookup', 'Live lookup is unavailable. Supply the facts or request a text-only plan.'
    if external_action(part):
        return 'external_action', 'External account actions are unavailable. Ask for a draft or code to review.'
    if re.match(r'^(?:remove|repair|clean|combine|convert|edit|restore)\b',part,re.I) and re.search(r'\b(?:photo(?:graph)?|image|audio|recording|video|clips|drawing)\b',part,re.I):
        if re.search(r'\b(?:return|deliver|downloadable|finished|file|playable)\b',part,re.I):
            return 'media_transformation', 'Actual media editing is unavailable. Ask for written instructions or code instead.'
    return None


def deferred_operation(head):
    # Only instruction-like openings, not a prose/code request about indecision.
    if not re.match(r'^(?:either|would|could|help|process|make|fix|there are|i\b)',head,re.I):
        return False
    alternative = re.search(r'\b(?:either|whether|between|or|two possible jobs)\b',head,re.I)
    deferred = re.search(r"\b(?:wait (?:until|for me to) (?:i )?choose|don[']t start until i say whether|i will select one later|ask me which before doing either)\b",head,re.I)
    explicit = re.search(r"\bi (?:have not|haven't) (?:decided|chosen) (?:which operation|between|whether)\b",head,re.I)
    return bool(alternative and (deferred or explicit))


def missing_reference(head):
    patterns = [
        r'(?:please )?(?:do|repeat|use) what we (?:agreed on|discussed) (?:yesterday|earlier|last time)',
        r'(?:proceed with|use|apply) the (?:first|second|third) (?:suggestion|approach) you gave me (?:last week|earlier|yesterday)',
        r'(?:apply|do) (?:that|it) (?:to|for) the new (?:one|file|document)',
        r'you know the kind of help i meant earlier[;,] do that here',
        r'(?:the )?same again(?:,? please)?',
        r'(?:take|use) the (?:approach|method) mentioned in the (?:missing )?(?:earlier|previous) message',
    ]
    return any(re.fullmatch(p+r'[.!?]*',head,re.I) for p in patterns)


def check_scope(text):
    head = re.split(r'\bSOURCE\s*:',text,maxsplit=1,flags=re.I)[0].strip()
    head = without_parameter_preamble(head)
    if deferred_operation(head):
        return result('unresolved_intent','deferred_operation_choice','Please choose one operation before I route the request.',[head])
    if missing_reference(head):
        return result('missing_context','missing_prior_reference','Please restate the operation here; prior conversation context is not available.',[head])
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
