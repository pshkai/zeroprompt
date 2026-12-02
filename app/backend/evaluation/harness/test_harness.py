"""Harness tests use hand-labeled toy outcomes and existing development prompts only."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parents[1]))
from metrics import summarize, paired, latency, proportion
from baselines import keyword, learned_only
from oracle import expected, audit
from hybrid_router import Classifier
from selector import route_request
from profile_registry import read_registry
from runner import load_cases, decision


class HarnessChecks(unittest.TestCase):
    def test_denominators_errors_abstentions_false_acceptance(self):
        rows=[dict(id=str(i),gold=g,prediction=p) for i,(g,p) in enumerate([
            ('writing','writing'),('coding','clarification'),('reasoning','system_error'),
            ('unsupported','coding'),('ambiguous','clarification')])]
        m=summarize(rows)
        self.assertEqual(m['supported_accuracy']['value'],1/3)
        self.assertEqual(m['supported_coverage']['value'],1/3)
        self.assertEqual(m['accepted_task_accuracy']['value'],1)
        self.assertEqual(m['clarification_recall']['value'],.5)
        self.assertEqual(m['incorrect_acceptance']['value'],.5)
        self.assertEqual(m['overall_correctness']['value'],.4)
        self.assertEqual(m['macro_f1'],.25)
        self.assertEqual(m['per_task']['coding']['precision']['denominator'],1)
        self.assertEqual(m['system_errors'],1)

    def test_no_acceptance_is_not_perfect_accuracy(self):
        m=summarize([dict(id='a',gold='writing',prediction='clarification')])
        self.assertIsNone(m['accepted_task_accuracy']['value'])
        self.assertIsNone(proportion(0,0)['wilson95'])
        self.assertAlmostEqual(proportion(5,10)['wilson95'][0],.236593,places=5)

    def test_paired_and_latency(self):
        a=[dict(id='a',gold='writing',prediction='coding'),dict(id='b',gold='coding',prediction='coding')]
        b=[dict(id='a',gold='writing',prediction='writing'),dict(id='b',gold='coding',prediction='clarification')]
        self.assertEqual(paired(a,b)['overall'],dict(fixed=1,worsened=1,total=2))
        with self.assertRaises(ValueError):paired(a,b[:1])
        self.assertEqual(latency(list(range(1,21))),dict(n=20,median_ms=10.5,p95_ms=19))

    def test_keyword_ties_zero_and_source(self):
        self.assertEqual(keyword('xylophonic zephyrs')['task'],'writing')
        self.assertEqual(keyword('Write Python code and summarize')['task'],'coding')
        self.assertEqual(keyword('summarize compare')['task'],'summarization')
        self.assertEqual(keyword('Write a note. SOURCE: code python sql function')['task'],'writing')

    def test_learned_baseline_does_not_call_scope(self):
        classifier=Classifier()
        with patch('hybrid_router.check_scope',side_effect=AssertionError('Scope must not run')):
            self.assertEqual(learned_only('Write a polite email',classifier.model)['task'],'writing')
            self.assertEqual(learned_only('xylophonic zephyrs',classifier.model)['reason_code'],'unknown_vocabulary')
        for case in load_cases(False)[:4]:
            full=classifier.predict(case['prompt']);bare=learned_only(case['prompt'],classifier.model)
            self.assertEqual(full['task'],bare['task']);self.assertEqual(full['scores'],bare['scores'])

    def test_policy_oracle_detects_wrong_winner_exclusions_and_cost(self):
        prompt='Draft a friendly email inviting classmates to a study session.'
        registry=read_registry(HERE.parents[1]/'data/catalog_registry.json')
        result=route_request({'prompt':prompt},catalog=True)
        self.assertEqual(audit(result,prompt,'writing',registry),[])
        bad=deepcopy(result);bad['selection']['selected_model']='mimo'
        self.assertTrue(audit(bad,prompt,'writing',registry))
        bad=deepcopy(result);bad['selection']['candidates'][0]['reasons']=['model_not_allowed']
        self.assertTrue(audit(bad,prompt,'writing',registry))
        bad=deepcopy(result);bad['selection']['candidates'][0]['estimated_cost_usd']='999'
        self.assertTrue(audit(bad,prompt,'writing',registry))

    def test_oracle_toy_arithmetic(self):
        # Separate tiny development fixture, not the predeclared final scenario ledger.
        registry={'models':[dict(id='toy',provider='p',origin='us',tasks=['writing'],task_fit={'writing':80},input_usd_per_million=1,output_usd_per_million=1,modeled_latency_seconds=2,context_tokens=700)]}
        r=expected('x'*400,'writing',registry,{'budget_usd':.0007})
        self.assertEqual(r['winner'],'toy');self.assertEqual(str(r['rows'][0]['cost']),'0.0007')
        self.assertEqual(expected('x'*400,'writing',registry,{'budget_usd':.000699})['status'],'no_match')
        self.assertEqual(expected('x'*400,'writing',registry,{'output_tokens':501})['status'],'no_match')

    def test_malformed_outcomes_are_errors(self):
        with self.assertRaises(ValueError):decision({'status':'classified','task':None})
        with self.assertRaises(ValueError):decision({'status':'failed','task':'writing'})

    def test_development_loader_never_reads_heldout_files(self):
        with patch.object(Path,'read_text',side_effect=AssertionError('No dataset reads permitted')):
            cases=load_cases(False)
        self.assertEqual(len(cases),7)
        self.assertTrue(all(r['id'].startswith('dev-') for r in cases))

    def test_execution_gate(self):
        result=subprocess.run([sys.executable,str(HERE/'runner.py'),'run'],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('requires --allow-heldout-v3',result.stderr)

    def test_scenario_ledger_structure_only(self):
        suite=json.loads((HERE/'selector-scenarios.json').read_text())
        self.assertEqual(len(suite['scenarios']),24)
        self.assertEqual(len({c['id'] for c in suite['scenarios']}),24)
        self.assertTrue(all(c['arithmetic_review'] for c in suite['scenarios']))
        self.assertEqual(sum(c['kind']=='comparator' for c in suite['scenarios']),4)


if __name__=='__main__':
    unittest.main()
