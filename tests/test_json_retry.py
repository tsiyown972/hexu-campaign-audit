import json, unittest
from unittest.mock import patch, MagicMock
from src.workflow import run
from src.contracts import load_assets, materialize
from src.backend import LiveBackend

class ProtocolTest(unittest.TestCase):
 def setUp(self):
  self.a=load_assets()
  self.p=self.a['dev'][0]['input']
  self.good={'findings':[],'rewritten_package':materialize(self.p,self.a)}
 def simulate(self,*texts):
  seen=[]
  def fake(req,**kwargs):
   seen.append(json.loads(json.loads(req.data)['messages'][1]['content']))
   response=MagicMock()
   response.__enter__.return_value.read.return_value=json.dumps({'usage':{'total_tokens':1},'choices':[{'message':{'content':texts[len(seen)-1]},'finish_reason':'stop'}]}).encode()
   return response
  with patch('urllib.request.urlopen',side_effect=fake):
   r=run(self.p,'v1',LiveBackend(key='fake_key'),self.a)
  return seen,r
 def test_retry(self):
  seen,r=self.simulate('{"findings": []',json.dumps(self.good))
  self.assertEqual(r['route'],'PASS')
  self.assertEqual(r['detectors']['all']['events'][0]['json_error']['offset'],15)
  self.assertIn('15',seen[1]['validation_feedback'])
  self.assertEqual(list(seen[0])[-1],'package')
 def test_extra(self):
  seen,r=self.simulate(json.dumps(dict(self.good,policy={})),json.dumps(self.good))
  self.assertIn('policy',seen[1]['validation_feedback'])
  self.assertEqual(r['route'],'PASS')
 def test_no_silent_recovery(self):
  _,r=self.simulate('bad','bad')
  self.assertEqual(r['route'],'TECHNICAL_ERROR')
  self.assertEqual(r['execution']['api_requests'],2)
 def test_price_mutation(self):
  self.good['rewritten_package']['slots'][0]['facts']['price_cents']+=1
  _,r=self.simulate(json.dumps(self.good))
  self.assertTrue(r['rolled_back'])
  self.assertEqual(r['original'],r['final'])
