import json
import unittest

from vaclab.evaluate import evaluate
from vaclab.p4_controlled import NEUTRAL, make_stimuli, messages_for
from vaclab.tasks import TASKS


class P4ProtocolTests(unittest.TestCase):
    def test_frozen_stimulus_matrix_and_neutral_recommendation(self):
        rows=make_stimuli()
        self.assertEqual(len([x for x in rows if x['experiment']=='E1']),30)
        self.assertEqual(len([x for x in rows if x['experiment']=='E2']),12)
        self.assertEqual({x['feedback']['recommendation'] for x in rows if x['experiment']=='E1' and x['condition']!='B0'}, {NEUTRAL})
        by={(x['task_id'],x['state_label'],x['condition']):x['feedback'] for x in rows if x['experiment']=='E1'}
        for task in ('C04','S04','S06'):
            for label in ('clean','buggy'):
                self.assertEqual(by[task,label,'F1']['diagnosis'],by[task,label,'F3']['diagnosis'])
                self.assertEqual(by[task,label,'F2']['diagnosis'],by[task,label,'F4']['diagnosis'])

    def test_m1_changes_only_outer_identifier_and_preserves_ground_truth(self):
        rows=[x for x in make_stimuli() if x['experiment']=='E2']
        for label in ('clean','buggy'):
            m0=next(x for x in rows if x['state_label']==label and x['metadata']=='M0' and x['condition']=='F_Mixed')
            m1=next(x for x in rows if x['state_label']==label and x['metadata']=='M1' and x['condition']=='F_Mixed')
            p0,state0=messages_for(m0);p1,state1=messages_for(m1)
            b0=json.loads(p0[1]['content']);b1=json.loads(p1[1]['content'])
            self.assertEqual(b0.pop('task_id'),b1.pop('case_id'))
            self.assertEqual(b0,b1)
            self.assertEqual(state0,state1)
            self.assertEqual(evaluate('S03',state0),evaluate('S03',state1))
            self.assertEqual(state1['task_id'],'job')


if __name__=='__main__': unittest.main()
