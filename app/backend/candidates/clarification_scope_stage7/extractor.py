"""Experimental compositional scope extraction; stdlib only, no fitted state.

Produces bounded evidence-based frames. Unknown syntax stays unresolved. This is
not a general parser, and it never calls the deployed classifier or selector.
"""
import re
from scope_contract import validate_frame

VERSION = 'scope-extractor-0.6'
VERBS = r'draft|write|compose|rewrite|polish|summarize|summarise|condense|extract|report|list|find|retrieve|fetch|check|compare|calculate|compute|solve|recommend|choose|implement|debug|refactor|explain|generate|create|deliver|send|email|transfer|close|cancel|book|upload|publish|print|add|test'
ARTIFACTS = r'(?:(?:an?|the)\s+)?(?:(?:concise|short|original|brief)\s+)*(?:summary|recap|poem|sonnet|slogan|story|calculation|comparison|python|ruby|javascript|email draft|email sent)\b'
COMMAND = rf'(?:(?:do not|never|don\x27t)\s+)?(?:{VERBS})\b'
OUTPUT_HEADER = r'(?:(?:two|three|four|\d+)\s+(?:(?:independent|unrelated|separate)\s+)?(?:outputs|deliverables)|(?:please\s+)?(?:provide|give me) both)'


def evidence(text, start, end):
    return {'start': start, 'end': end, 'text': text[start:end]}


def regions_of(text):
    """Content masking is governed by the enclosing request, not quote marks alone."""
    intervals = []
    marker = re.search(r'\bSOURCE\s*:', text, re.I)
    stop = marker.start() if marker else len(text)
    if marker:
        intervals.append((marker.start(), len(text)))
    head = text[:stop]
    # Quoted text/code is data only under an explicit transform/compose governor.
    governed = re.match(r'\s*(?:please\s+)?(?:write|draft|compose|rewrite|summari[sz]e|extract|print|explain|debug)\b', head, re.I)
    if governed:
        intervals.extend((m.start(), m.end()) for m in re.finditer(r'```[\s\S]*?```|"[^"\n]*"|“[^”\n]*”', head))
    intervals.sort()
    regions, cursor = [], 0
    for a, b in intervals:
        if a < cursor:
            continue
        if a > cursor:
            regions.append({'role': 'instruction', 'span': evidence(text, cursor, a)})
        regions.append({'role': 'content', 'span': evidence(text, a, b)})
        cursor = b
    if cursor < len(text):
        regions.append({'role': 'instruction', 'span': evidence(text, cursor, len(text))})
    return regions


def operation_kind(s):
    """Resolve requested artifact before considering topical capability words."""
    s = re.sub(r'^(?:do not|never|don\x27t)\s+', '', s, flags=re.I).lower().strip()
    if re.match(r'(?:implement|debug|refactor|test)\b', s) or re.match(r'(?:write|create|generate|add|explain)\b.{0,50}\b(?:code|python|ruby|javascript|sql|function|parser|validator|unit tests)\b', s):
        return 'coding', 'text_code'
    if re.match(r'(?:draft|compose|rewrite|polish|write)\b', s):
        return 'writing', 'text_code'
    if re.match(r'(?:summari[sz]e|condense|extract|report|list)\b', s):
        return 'summarization', 'text_code'
    if re.match(r'(?:compare|calculate|compute|solve|recommend|choose)\b', s):
        return 'reasoning', 'text_code'
    if re.match(r'(?:send|email|transfer|close|cancel|book|upload|publish)\b', s):
        return None, 'external_action'
    if re.match(r'(?:generate|create|deliver)\b', s) and re.search(r'\b(?:audio|video|image|recording|playable|photograph)\b', s):
        return None, 'media'
    if re.match(r'(?:find|retrieve|fetch|check|what is)\b', s):
        supplied = re.search(r'\b(?:supplied|provided|pasted|recorded|listed)\b', s)
        external = re.search(r'\b(?:website|web|portal|live|right now)\b', s)
        if external:
            return None, 'external_live'
        if supplied:
            return 'summarization', 'text_code'
    nominal = re.sub(r'^(?:an?|the)\s+', '', s)
    nominal = re.sub(r'^(?:(?:concise|short|original|brief)\s+)+', '', nominal)
    # Resolve a bounded noun phrase's head, not a task word in its topic tail.
    # For example, "a lake poem about Python" is prose, not coding.
    head = re.match(r'(?:[a-z]+\s+){0,3}?(poem|sonnet|slogan|story|summary|recap|calculation|comparison)\b', nominal)
    if head:
        noun = head.group(1)
        task = 'summarization' if noun in {'summary', 'recap'} else 'reasoning' if noun in {'calculation', 'comparison'} else 'writing'
        return task, 'text_code'
    for pattern, task in [(r'(?:summary|recap)\b', 'summarization'), (r'(?:poem|sonnet|slogan|story|email draft)\b', 'writing'), (r'(?:calculation|comparison)\b', 'reasoning'), (r'(?:python|ruby|javascript)\b', 'coding')]:
        if re.match(pattern, nominal):
            return task, 'text_code'
    if re.match(r'email sent\b', nominal):
        return None, 'external_action'
    return None, 'unknown'


def live_question_method(text, left, right):
    """Bounded evidence of a retrieval method supporting the preceding question.

    Shared external capability alone is insufficient. Require a question boundary,
    a source-only check command and a grounded lexical/source-domain connection.
    """
    if any(o['role'] != 'requested' or o['commitment'] != 'chosen' or o['negated']
           or o['capability'] != 'external_live' for o in (left, right)):
        return None
    question = left['evidence']['text'].lower()
    method = right['evidence']['text'].lower()
    between = text[left['evidence']['end']:right['evidence']['start']]
    if not re.fullmatch(r'\?\s*(?:please\s+)?', between, re.I):
        return None
    if not re.match(r'^what is\b', question):
        return None
    source = re.fullmatch(r'check\s+(?:the\s+)?([a-z]+(?:[ -][a-z]+){0,7})\s+website', method)
    if not source:
        return None
    source_name = source.group(1)
    # Exclude modifiers that explicitly request another or unrelated source.
    if re.search(r'\b(?:another|different|unrelated|separate|other)\b', source_name):
        return None
    ignored = {'what', 'is', 'the', 'a', 'an', 'my', 'our', 'its', 'now', 'right',
               'current', 'live', 'latest', 'today', 'level', 'for', 'of', 'in',
               'authority', 'official', 'service', 'website', 'check'}
    q_tokens = set(re.findall(r'[a-z]+', question)) - ignored
    s_tokens = set(re.findall(r'[a-z]+', source_name)) - ignored
    shared = sorted(q_tokens & s_tokens)
    # A small declared domain alias handles water level -> river authority.
    # This is an interpretation cue, not verification of source capabilities.
    water_source = bool(re.search(r'\b(?:water|river) (?:level|height)\b', question)
                        and re.fullmatch(r'(?:river|water) (?:authority|monitoring)', source_name))
    if not shared and not water_source:
        return None
    return {'rule': 'live_question_source_method',
            'basis': 'shared_subject_tokens' if shared else 'water_level_source_alias',
            'shared_subject_tokens': shared, 'question': left['evidence'],
            'method': right['evidence']}


def referential_support(text, left, right):
    """Link a bounded explicit back-reference, not merely matching task labels."""
    if any(o['role'] != 'requested' or o['commitment'] != 'chosen' or o['negated']
           for o in (left, right)):
        return None
    gap = text[left['evidence']['end']:right['evidence']['start']]
    if not re.fullmatch(r'\s*(?:and(?: then)?|[;.!?])\s*(?:(?:then|please)\s+)?', gap, re.I):
        return None
    lhs, rhs = left['evidence']['text'].lower(), right['evidence']['text'].lower()
    basis = None
    if left['task'] == 'writing' and left['capability'] == 'text_code' and right['capability'] == 'external_action':
        # Deliberately bound the antecedent to one stated communication artifact.
        artifact = re.fullmatch(r'(?:draft|write|compose)\s+(?:(?:a|an|the|my)\s+)?(?:[a-z]+\s+){0,2}(email|message|letter|notice)', lhs)
        sent = re.fullmatch(r'send\s+(it|the draft|that (?:email|message|letter|notice))(?:\s+(?:through|via|to)\s+[^;.!?]+)?', rhs)
        if artifact and sent and not re.search(r'\b(?:and|or)\b', rhs):
            ref = sent.group(1)
            if ref in {'it', 'the draft'} or ref == 'that ' + artifact.group(1):
                basis = 'drafted_communication_reference'
    if left['task'] == right['task'] == 'reasoning' and left['capability'] == right['capability'] == 'text_code':
        comparison = re.match(r'^compare\s+', lhs) and re.search(r'\b(?:with|versus|vs|and|two|both|these|those)\b', lhs)
        recommendation = re.fullmatch(r'recommend\s+(?:one(?: of (?:them|these|those))?|(?:the )?(?:better|best|cheaper) (?:one|option)|one of (?:these|those) (?:options|plans))', rhs)
        if comparison and recommendation:
            basis = 'compared_options_reference'
    if basis is None:
        return None
    return {'rule': 'referential_support', 'basis': basis,
            'antecedent': left['evidence'], 'dependent': right['evidence']}


def input_facts(text, regions, operations, instruction_text):
    """Infer bounded provenance/availability facts without changing task intent.

    Source data and literal output constraints are distinct. Provenance can be
    stated even when the actual source is absent; availability is tracked apart.
    """
    findings = []
    present_source = False
    for region in regions:
        if region['role'] != 'content':
            continue
        s = region['span']
        explicit = re.match(r'SOURCE\s*:', s['text'], re.I)
        body = s['text'][explicit.end():].strip() if explicit else s['text'].strip(' "“”`\n\r')
        if not body:
            continue
        # Source markers designate input. Other quotations are input only when
        # governed by a transformation, not by composing a scene containing a line.
        governor = text[:s['start']]
        transform = re.match(r'\s*(?:please\s+)?(?:summari[sz]e|rewrite|extract|condense|debug|explain)\b', governor, re.I)
        if explicit or transform:
            present_source = True
            findings.append({'rule': 'explicit_source' if explicit else 'transformation_input', 'span': s})
    references = list(re.finditer(r'\b(?:supplied|provided|pasted|from (?:this|my) table)\b', instruction_text, re.I))
    findings.extend({'rule': 'stated_source_provenance', 'span': evidence(text, m.start(), m.end())} for m in references)
    # Quantities used in a chosen reasoning operation are data; output lengths,
    # arbitrary numbers in prose and purely hypothetical choices are not enough.
    for op in operations:
        if op['task'] != 'reasoning' or op['commitment'] != 'chosen' or op['negated']:
            continue
        start, end = op['evidence']['start'], op['evidence']['end']
        clause = instruction_text[start:end]
        prices = list(re.finditer(r'\b(?:for|at)\s+[$£€]?\s*\d+(?:[.,]\d+)?\b', clause, re.I))
        rates = re.search(r'\busing (?:these|the following) (?:fares|prices|rates|costs)\s*:', clause, re.I)
        if len(prices) >= 2:
            findings.extend({'rule': 'inline_comparison_values', 'span': evidence(text, start+m.start(), start+m.end())} for m in prices)
        elif rates and len(re.findall(r'\b\d+(?:[.,]\d+)?\b', clause[rates.end():])) >= 2:
            findings.append({'rule': 'inline_labeled_values', 'span': evidence(text, start+rates.start(), end)})
    missing_inputs = []
    for op in operations:
        if op['task'] != 'writing' or op['negated'] or op['commitment'] != 'chosen':
            continue
        if not re.match(r'rewrite\s+(?:my|this|the|our|that)\s+(?:paragraph|invitation|letter|email|message|text|sentence|notice)\b', op['evidence']['text'], re.I):
            continue
        # A local colon-delimited rewrite body is an input even without SOURCE.
        tail = text[op['evidence']['start']:]
        inline = re.search(r':\s*(?!SOURCE\s*:)(\S[\s\S]*)', tail, re.I)
        inline_body = bool(inline and inline.group(1).strip(' "“”\n\r'))
        if inline_body and not present_source:
            findings.append({'rule': 'inline_rewrite_source', 'span': evidence(text, op['evidence']['start']+inline.start(1), len(text))})
        if not present_source and not inline_body:
            missing_inputs.append({'rule': 'missing_rewrite_source', 'span': op['evidence']})
    return {'supplied': bool(findings), 'source_content_present': any(x['rule'] != 'stated_source_provenance' for x in findings),
            'origin_evidence': findings, 'missing_input_evidence': missing_inputs}


def extract(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError('A nonempty English request is required')
    regions = regions_of(text)
    chars = list(text)
    for r in regions:
        if r['role'] == 'content':
            chars[r['span']['start']:r['span']['end']] = ' ' * (r['span']['end'] - r['span']['start'])
    masked = ''.join(chars)
    lower = masked.lower()
    frame = {'text': text, 'regions': regions, 'evidence': [], 'operations': [], 'relations': [],
             'data_origin': 'unspecified', 'context': 'resolvable', 'commitment': 'chosen', 'complete': True}
    notes = []
    # These cues describe commitment to an operation, not choosing an answer.
    deferred = re.search(r'\b(?:operation is undecided|task yet|picked an operation|wait for my choice|wait for my decision|ask (?:me )?(?:which|whether)|ask me to choose|before doing anything)\b', lower)
    if deferred:
        frame['commitment'] = 'deferred'
        frame['evidence'].append(evidence(text, deferred.start(), deferred.end()))
    missing_prior = re.search(r'\b(?:operation|task)\b.{0,55}\b(?:conversation|yesterday|before this chat|last week|agreed on)\b', lower)
    if missing_prior and not deferred:
        frame['context'] = 'missing_prior_operation'
        frame['evidence'].append(evidence(text, missing_prior.start(), missing_prior.end()))
    vague = re.search(r'\b(?:do something helpful|do something useful|help (?:me )?with (?:it|this))\b', lower)
    if vague and not missing_prior and not deferred:
        frame['context'], frame['commitment'] = 'missing_operation', 'absent'
        frame['evidence'].append(evidence(text, vague.start(), vague.end()))
    if re.search(r'\b(?:title|filename|name)\b.{0,25}\b(?:undecided|later)\b|\b(?:not picked|not chosen)\s+(?:a )?(?:filename|title)|\b(?:paste|supply) (?:later|tomorrow)\b', lower) and not deferred:
        frame['context'] = 'missing_parameter'
    # Consume only the header itself. Split its body even when a deliverable's
    # vocabulary is unknown; recognition must not determine whether it exists.
    coverage = []
    header = re.match(rf'\s*{OUTPUT_HEADER}\s*:', masked, re.I)
    list_mode = bool(header)
    if header:
        coverage.append({'kind': 'header', 'span': evidence(text, 0, header.end())})
        masked = ' ' * header.end() + masked[header.end():]
    # Preserve context prefixes separately, and still inspect their remainder.
    context_prefix = re.match(rf'\s*(?:the (?:title|filename|name) is (?:undecided|not chosen),\s*but\s+|from (?:this|the|my|the supplied) (?:table|list|log),\s*|use the same [a-z ]+? tone to\s+)(?={COMMAND})', masked, re.I)
    if context_prefix:
        coverage.append({'kind': 'context', 'span': evidence(text, 0, context_prefix.end())})
        masked = ' ' * context_prefix.end() + masked[context_prefix.end():]
    # Segmentation retains original offsets and distinguishes coordinating phrases.
    separators = rf'[;\n]+|[.!?](?=\s|$)|\b(?:and(?: independently| also)?|then|separately|independently|or)\s+(?=(?:{COMMAND}|{ARTIFACTS}))|:\s*(?=["\u201c]?(?:{COMMAND}|{ARTIFACTS}))'
    if list_mode:
        separators += r'|,\s*(?:and\s+)?|\band\s+'
    if deferred:
        # A chosen answer's options are not task alternatives. Enable this only
        # after explicit operation deferral; modifiers need not be recognized.
        separators += r'|:\s*|\b(?:or|and)\s+(?=(?:an?|the)\s+)'
    ranges, start = [], 0
    for m in re.finditer(separators, masked, re.I):
        ranges.append((start, m.start()))
        start = m.end()
    ranges.append((start, len(text)))
    unknown = []
    for a, b in ranges:
        piece = masked[a:b]
        # Remove polite/discourse wrappers only, without changing source coordinates.
        prefix = re.match(r'\s*["“]?\s*(?:(?:could|would|can) you\s+)?(?:please\s+)?(?:(?:separately|then|instead)[,:]?\s+)?', piece, re.I)
        a += prefix.end()
        while b > a and masked[b-1] in ' \t\r\n,."”':
            b -= 1
        s = masked[a:b]
        if not s.strip():
            continue
        if deferred:
            # A statement about commitment is not itself another deliverable.
            if re.fullmatch(r'(?:the|my) (?:operation|task|choice) is (?:undecided|unselected|not chosen)', s, re.I):
                coverage.append({'kind': 'scope_context', 'span': evidence(text, a, b)})
                continue
            # Keep the governing preamble as context while extracting its first
            # alternative, which must not disappear with the preamble.
            option_prefix = re.search(r'\b(?:between|whether i want|should this become)\s+(?=(?:an?|the)\s+)', s, re.I)
            if option_prefix:
                coverage.append({'kind': 'scope_context', 'span': evidence(text, a, a + option_prefix.end())})
                a += option_prefix.end()
                s = masked[a:b]
        task, cap = operation_kind(s)
        # Explicitly requested but underspecified operations are still facts.
        # Preserve their evidence; never guess their absent task/capability.
        prior_placeholder = bool(missing_prior and re.match(r'(?:perform|use|repeat|apply|do)\b', s, re.I))
        vague_placeholder = bool(vague and re.match(r'(?:do something (?:helpful|useful)|help (?:me )?with (?:it|this))\b', s, re.I))
        unknown_alternative = bool(deferred and re.match(r'(?:an?|the)\s+', s, re.I) and cap == 'unknown')
        placeholder = prior_placeholder or vague_placeholder or unknown_alternative
        if cap == 'unknown' and not placeholder:
            # Structural headers and parameter context do not assert an operation.
            metadata = re.fullmatch(r'(?:i have not picked a filename|the title is undecided|(?:please )?execute this instruction)', s, re.I)
            if metadata:
                coverage.append({'kind': 'context', 'span': evidence(text, a, b)})
                continue
            # Scope-level ambiguity can decide clarification without recovering
            # every alternative. Keep this separately visible, not as parsed ops.
            if deferred or missing_prior or vague:
                coverage.append({'kind': 'scope_context', 'span': evidence(text, a, b)})
                continue
            unknown.append(evidence(text, a, b))
            coverage.append({'kind': 'unrecognized', 'span': evidence(text, a, b)})
            continue
        op = {'id': f'op{len(frame["operations"])+1}', 'evidence': evidence(text, a, b),
              'action_artifact': text[a:b], 'task': task, 'capability': cap,
              'role': 'requested', 'commitment': 'deferred' if deferred else 'uncertain' if vague_placeholder else 'chosen',
              'negated': bool(re.match(r'(?:do not|never|don\x27t)\b', s, re.I))}
        frame['operations'].append(op)
        frame['evidence'].append(op['evidence'])
        coverage.append({'kind': 'operation', 'operation_id': op['id'], 'span': op['evidence']})
        if placeholder:
            notes.append('An explicitly requested operation has unknown facts; its task and capability are not inferred.')
    active = [o for o in frame['operations'] if not o['negated']]
    relation_evidence = []
    for left, right in zip(active, active[1:]):
        rhs = right['action_artifact'].lower()
        explicit_independent = re.search(r'\b(?:separate|unrelated|independent|separately|independently)\b', lower)
        supporting = left['task'] == right['task'] == 'coding' and re.search(r'\b(?:tests? for|explain|debug|refactor)\b', rhs)
        source_method = None if explicit_independent else live_question_method(text, left, right)
        if source_method:
            supporting = True
            relation_evidence.append({'from': left['id'], 'to': right['id'], **source_method})
        reference = None if explicit_independent else referential_support(text, left, right)
        if reference:
            supporting = True
            relation_evidence.append({'from': left['id'], 'to': right['id'], **reference})
        kind = 'alternatives' if deferred else 'same_artifact_support' if supporting and not explicit_independent else 'independent'
        frame['relations'].append({'kind': kind, 'from': left['id'], 'to': right['id']})
    inputs = input_facts(text, regions, frame['operations'], lower)
    supplied = inputs['supplied']
    if inputs['missing_input_evidence'] and frame['context'] == 'resolvable':
        frame['context'] = 'missing_parameter'
    live = any(o['capability'] == 'external_live' and not o['negated'] for o in frame['operations'])
    frame['data_origin'] = 'mixed' if supplied and live else 'external_live' if live else 'supplied' if supplied else 'unspecified'
    # Declared output counts are a second completeness check. They do not assign
    # task families and cannot repair a missing operation by themselves.
    declared = None
    if header:
        count = re.search(r'\b(two|three|four|\d+|both)\b', header.group(), re.I)
        if count:
            value = count.group().lower()
            declared = {'two': 2, 'three': 3, 'four': 4, 'both': 2}.get(value)
            if declared is None:
                declared = int(value)
    count_mismatch = declared is not None and len(frame['operations']) != declared
    if count_mismatch:
        frame['complete'] = False
        notes.append('Declared output count differs from extracted operations.')
    if unknown and not (deferred or missing_prior or vague):
        frame['complete'] = False
        notes.append('Unrecognized instruction regions remain; no silent proceed.')
    if not frame['operations'] and not (deferred or missing_prior or vague):
        frame['complete'], frame['context'], frame['commitment'] = False, 'uncertain', 'uncertain'
    if not frame['evidence']:
        frame['evidence'] = [evidence(text, 0, len(text))]
    validate_frame(frame)
    return {'version': VERSION, 'frame': frame, 'unrecognized_regions': unknown,
            'coverage': coverage, 'declared_outputs': declared, 'notes': notes,
            'relation_evidence': relation_evidence,
            'input_facts': inputs,
            'known_operation_facts': all(o['capability'] != 'unknown' and (o['capability'] != 'text_code' or o['task'] is not None) for o in frame['operations']) if frame['operations'] else False}
