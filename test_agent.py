import unittest,json
from pathlib import Path
from agent import make_agent
from model import predict,route
from fastapi.testclient import TestClient
from server import app
R=Path(__file__).resolve().parent
read=lambda n:json.loads((R/n).read_text())
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(c):
  c.policy=read('policy.json');c.model=read('router_model.json');c.cfg=read('config.json');c.graph=make_agent(c.model,c.policy,**c.cfg)
 def test_blank_abstains(self):self.assertEqual(self.graph.invoke({'query':''})['decision'],'abstain')
 def test_branch(self):
  for label in ['information','secure_handoff','urgent_handoff','abstain']:
   rows=read('evaluation_rows.json'); r=next(r for r in rows if r['route']==label);v=self.graph.invoke({'query':r['query']})
   self.assertEqual(v['decision'],label);self.assertEqual(v['trace'][-1]['node'],'verify');self.assertEqual(v['source'],r['source'])
 def test_outside_intent(self):self.assertEqual(route({'intent':'weather','score':1,'margin':1},self.policy,0,0),'abstain')
 def test_threshold(self):self.assertEqual(route({'intent':'apr','score':0,'margin':1},self.policy,.1,0),'abstain')
 def test_report(self):
  rows=read('evaluation_rows.json');report=read('report.json');self.assertEqual(len(rows),5500)
  self.assertEqual(sum(r['route']==r['gold_route'] for r in rows),report['guarded']['route_correct'])
  self.assertTrue(all(r['source']==None if r['route']=='abstain' else r['source']=='demo-policy/'+r['predicted_intent'] for r in rows))
 def test_api(self):
  c=TestClient(app);self.assertEqual(c.get('/api/health').json()['engine'],'LangGraph');self.assertEqual(c.post('/api/chat',json={'query':'what is the weather'}).status_code,200);self.assertEqual(c.post('/api/chat',json={'query':''}).status_code,422)
if __name__=='__main__':unittest.main()
