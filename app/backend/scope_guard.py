"""Explainable scope checks, not a general semantic parser or security boundary."""
import re

SCOPE_VERSION = "scope-0.1"
ACTION = r"(?:write|draft|compose|rewrite|summari[sz]e|condense|recap|extract|calculate|compute|solve|compare|evaluate|analy[sz]e|debug|fix|implement|refactor|build|create|generate|make|draw|paint|render|record|book|reserve|send|publish|post|buy|purchase|delete|upload|browse|search|find|check|explain)"
PREFIX = re.compile(r"^(?:(?:please|also|then|next)\s+|(?:can|could|would|will)\s+you\s+|i\s+(?:want|need)\s+you\s+to\s+)", re.I)
TEXT_ARTIFACT = re.compile(r"\b(?:prompt|captions?|descriptions?|scripts?|stor(?:y|ies)|scenes?|poems?|lyrics|narration|outline|instructions|email|letter|message|note|article|essay|report|invitation|summary|code|function|program|algorithm|html|css|svg)\b", re.I)
MEDIA = re.compile(r"\b(?:images?|pictures?|photos?|photographs?|paintings?|illustrations?|logos?|posters?|videos?|animations?|audio|voice recordings?|recordings?|soundtracks?|music|songs?)\b", re.I)


def clauses(text):
    # Respect the existing explicit source boundary; do not inspect supplied source.
    head = re.split(r"\bSOURCE\s*:", text, maxsplit=1, flags=re.I)[0]
    pieces = re.split(
        r"(?:[;\n]+\s*|[.!?]\s+|\s+(?:and(?:\s+also|\s+then)?|then|also)\s+)(?=(?:please\s+)?" + ACTION + r"\b)",
        head, flags=re.I)
    cleaned = []
    for piece in pieces:
        piece = piece.strip(" \t\r\n.-")
        while PREFIX.match(piece):
            piece = PREFIX.sub("", piece, count=1).strip()
        if piece and not re.match(r"^(?:do not|don't|never)\b", piece, re.I):
            cleaned.append(piece)
    return cleaned


def unsupported(clause):
    # Only requested operations at the start of a clause, not topic mentions.
    if re.match(r"^i\s+(?:want|need|would like)\s+(?:an?\s+)?", clause, re.I):
        clause = re.sub(r"^i\s+(?:want|need|would like)\s+", "create ", clause, flags=re.I)
    if re.match(r"^(?:create|generate|make|draw|paint|render|record)\b", clause, re.I):
        media = MEDIA.search(clause)
        artifact = TEXT_ARTIFACT.search(clause)
        text_compound = re.search(r"\b(?:image|video|audio|painting|photo|song|animation)\s+(?:prompts?|scripts?|descriptions?|captions?|lyrics|code)\b", clause, re.I)
        if media and not text_compound and (not artifact or media.start() < artifact.start()):
            return "media_generation", "Actual image, audio or video generation is outside this text-only prototype. Ask for a textual prompt, script or code instead."
    if re.match(r"^(?:book|reserve)\b", clause, re.I):
        return "external_action", "Booking and reservations require external tools, which are not connected. Ask for a draft message or a comparison instead."
    if re.match(r"^(?:send|publish|post|buy|purchase|delete|upload)\b", clause, re.I):
        if re.match(r"^send\s+me\s+(?:an?\s+|the\s+)?(?:summary|draft|explanation|example|code|recap)\b", clause, re.I):
            return None
        # Code-writing instructions start with their own write/implement operation.
        return "external_action", "Executing actions in external apps is not supported. Request text or code to review instead."
    if re.match(r"^(?:browse|search)\s+(?:the\s+)?(?:web|internet)\b", clause, re.I) or re.match(r"^(?:check|find)\b.*\b(?:live|current|latest|right now)\b", clause, re.I):
        return "live_lookup", "Live web lookup is not connected. Provide the source text or ask for a plan."
    return None


def explicit_task(clause):
    # These cues detect distinct requested operations only; accepted classification
    # still comes from the learned model. Topic words alone are not task commands.
    prose = re.search(r"\b(?:email|letter|poems?|stor(?:y|ies)|scenes?|captions?|invitation|announcement|greeting|slogan|blog|article|speech|message|description|narration|lyrics|outline)\b", clause, re.I)
    code = re.search(r"\b(?:code|function|program|script|app|application|sql|python|javascript|html|css)\b", clause, re.I)
    if re.match(r"^(?:summari[sz]e|condense|recap|extract)\b", clause, re.I) or re.match(r"^write\s+(?:a\s+)?(?:brief\s+)?summary\b", clause, re.I):
        return "summarization"
    if re.match(r"^(?:produce|provide|give|make|prepare)\b", clause, re.I) and re.search(r"\b(?:summary|synopsis|recap|digest)\b", clause, re.I):
        return "summarization"
    if re.match(r"^restate\b", clause, re.I) and re.search(r"\b(?:final|corrected|latest|concisely|briefly)\b", clause, re.I):
        return "summarization"
    if re.match(r"^(?:write|draft|compose|rewrite|create|generate|craft|invent|turn|transform)\b", clause, re.I) and prose and (not code or prose.start() < code.start()):
        return "writing"
    if re.match(r"^(?:debug|refactor|implement)\b", clause, re.I):
        return "coding"
    if re.match(r"^(?:write|create|generate|make|build|fix|explain)\b", clause, re.I) and re.search(r"\b(?:code|function|program|script|app|application|sql|python|javascript|html|css)\b", clause, re.I):
        # A narration script is prose, not an executable script.
        if not re.search(r"\b(?:narration|video|speech|movie|film|podcast)\s+script\b", clause, re.I):
            return "coding"
    if re.match(r"^(?:summari[sz]e|condense|recap|extract)\b", clause, re.I) or re.match(r"^write\s+(?:a\s+)?(?:brief\s+)?summary\b", clause, re.I):
        return "summarization"
    if re.match(r"^(?:calculate|compute|solve|compare|evaluate|analy[sz]e)\b", clause, re.I):
        return "reasoning"
    # Quantitative questions can follow the supplied facts without an imperative.
    if re.search(r"\b(?:what|which)\s+(?:fraction|percentage|proportion|ratio)\b|\bhow\s+(?:many|much)\b.*\b(?:remain|left|total|each)\b", clause, re.I):
        return "reasoning"
    if re.match(r"^explain\s+why\b",clause,re.I) and not code:
        return "reasoning"
    if re.match(r"^(?:write|draft|compose|rewrite)\b", clause, re.I):
        return "writing"
    return None


def missing_options(text):
    # Full-request patterns only: supplied names, a list or source must not be
    # discarded. This checks the latest request, not conversation history.
    request=text.strip()
    prefix=r"(?:(?:please|so|then)\s+)?"
    referent=r"(?:one|option|choice|of (?:these|them)|of these (?:options|choices))"
    qualifier=r"(?:\s+(?:for (?:me|us|my needs|our needs)|in (?:my|our|this) situation|here))?"
    patterns=[
        r"which(?:\s+"+referent+r")?\s+(?:is|would be)\s+(?:the\s+)?(?:best|better)"+qualifier,
        r"which(?:\s+"+referent+r")?\s+(?:should (?:i|we) (?:choose|pick)|would you recommend)"+qualifier,
        r"(?:what|which)\s+should (?:i|we) (?:choose|pick)"+qualifier,
        r"(?:help me (?:choose|pick)|compare)\s+(?:between )?(?:them|these|these options)"+qualifier,
    ]
    return any(re.fullmatch(prefix+p+r"[.!?\s]*",request,re.I) for p in patterns)


def check_scope(text):
    parts = clauses(text)
    if missing_options(text):
        return dict(status='needs_clarification',task=None,scores={},features=[],
                    reason_code='missing_options',reason='The request refers to choices without identifying them in this message.',
                    clarification='Which options are you comparing, and what matters most to you?',scope_version=SCOPE_VERSION)
    # A bare referent or unnamed comparison supplies no usable task context.
    # Match complete requests, so "fix this Python function: ..." is not blocked.
    if re.fullmatch(r"\s*(?:please\s+)?(?:(?:fix|improve|change|explain|do)\s+(?:it|this|that)(?:\s+for me)?|which\s+(?:(?:one|option)\s+)?is\s+(?:better|best)|what\s+should\s+i\s+choose)[.!?\s]*", text, re.I):
        return dict(status='needs_clarification',task=None,scores={},features=[],
                    reason_code='missing_intent',reason='The requested object or comparison options are missing.',
                    clarification='Please provide the item or options you want help with.',scope_version=SCOPE_VERSION)
    hits = []
    tasks = []
    for part in parts:
        issue = unsupported(part)
        if issue:
            hits.append(dict(code=issue[0], explanation=issue[1], clause=part))
        else:
            task = explicit_task(part)
            if task and task not in tasks:
                tasks.append(task)
    if hits:
        return dict(status="needs_clarification", task=None, scores={}, features=[],
                    reason_code="unsupported_request", reason=hits[0]["explanation"],
                    clarification="Please restate the request as one supported text task: writing, summarization, reasoning or coding.",
                    scope_version=SCOPE_VERSION, scope_evidence=hits, detected_tasks=tasks)
    if len(tasks) > 1:
        return dict(status="needs_clarification", task=None, scores={}, features=[],
                    reason_code="multiple_tasks",
                    reason="The request contains distinct tasks: " + ", ".join(tasks) + ".",
                    clarification="Which task should be handled first? Submit that task separately.",
                    scope_version=SCOPE_VERSION, detected_tasks=tasks)
    if parts and all(re.fullmatch(r"(?:can you help|help(?: me)?(?: with this)?|do it|this one(?: please)?|please|continue|go ahead)[.!?]*", p, re.I) for p in parts):
        return dict(status="needs_clarification", task=None, scores={}, features=[],
                    reason_code="missing_intent", reason="No specific task was supplied.",
                    clarification="What would you like written, summarized, worked out or coded?",
                    scope_version=SCOPE_VERSION)
    return None
