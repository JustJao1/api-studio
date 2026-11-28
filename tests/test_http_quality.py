"""Integration tests over real HTTP using an isolated local server."""
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from run import LocalHandler

class HTTPQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),LocalHandler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)
    def call(self,method,payload=None,host="localhost:8765",content_type="application/json"):
        conn=http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=5)
        try:
            conn.request(method,"/api/workspace",None if payload is None else json.dumps(payload),{"Host":host,"Content-Type":content_type})
            res=conn.getresponse()
            body=res.read()
            return res.status,json.loads(body) if res.getheader("Content-Type","").startswith("application/json") else body
        finally:
            conn.close()
    def test_health(self):
        status,body=self.call("GET")
        self.assertEqual(status,200)
        self.assertEqual(body["mode"],"portfolio-sandbox")
    def test_invalid_host(self):
        self.assertEqual(self.call("GET",host="example.invalid")[0],403)
    def test_content_type_and_project_validation(self):
        self.assertEqual(self.call("POST",{"project":"api","action":"state"},content_type="text/plain")[0],400)
        self.assertEqual(self.call("POST",{"project":"wrong","action":"state"})[0],400)
    def test_snapshot_isolation(self):
        status,body=self.call("POST",{"project":"api","action":"save","data":{"name":"quality-test","method":"GET","url":"/sample/health"}})
        self.assertEqual(status,200)
        saved=body["result"]["id"]
        status,restored=self.call("POST",{"project":"api","action":"state","snapshot":body["snapshot"]})
        self.assertEqual(status,200)
        self.assertIn(saved,[x["id"] for x in restored["result"]["requests"]])
        status,fresh=self.call("POST",{"project":"api","action":"state"})
        self.assertEqual(status,200)
        self.assertNotIn(saved,[x["id"] for x in fresh["result"]["requests"]])
    def test_credentials_and_external_url_rejected(self):
        data={"method":"GET","url":"/sample/health","headers":{"Authorization":"fake-test-only"}}
        self.assertEqual(self.call("POST",{"project":"api","action":"save","data":data})[0],400)
        self.assertEqual(self.call("POST",{"project":"api","action":"send","data":{"method":"GET","url":"https://example.com"}})[0],400)
