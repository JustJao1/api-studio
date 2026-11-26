import unittest
from api.workspace import process

class WorkspaceTest(unittest.TestCase):
    def setUp(self):self.snapshot=None
    def request(self,action,data=None):
        r=process({'project':'api','action':action,'data':data or {},'snapshot':self.snapshot})
        self.snapshot=r['snapshot']
        return r['result']
    def test_primary_flow(self):
        self.request('state')
        result=self.request('send',{'method':'GET','url':'/sample/products','assertions':[{'op':'status','value':200}]})
        self.assertEqual(result['status'],200)
        self.assertEqual(len(result['json']['items']),2)
        self.assertTrue(result['tests'][0]['pass'])
    def test_reject_other_project(self):
        with self.assertRaises(ValueError):
            process({'project':'affiliate','action':'state','data':{}})
