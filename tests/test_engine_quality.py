"""Unit tests for the actual API Studio engine."""
import unittest
from api.workspace import sample_call
from engine import check_assertions, path_get, substitute

class EngineQuality(unittest.TestCase):
    def test_nested_paths(self):
        self.assertEqual(path_get({"items":[{"id":7}]},"items.0.id"),7)
        with self.assertRaises(ValueError):
            path_get({"items":[]},"items.0")
    def test_variables(self):
        self.assertEqual(substitute("/{{id}}",{"id":42}),"/42")
        with self.assertRaises(ValueError):
            substitute("{{missing}}",{})
    def test_assertions(self):
        response=sample_call("/sample/products")
        assertions=[{"op":"status","value":200},{"op":"type","path":"items","value":"array"},{"op":"equals","path":"total","value":2},{"op":"exists","path":"missing"},{"op":"latency","value":1000},{"op":"unknown","path":"total"}]
        self.assertEqual([x["pass"] for x in check_assertions(response,assertions)],[True,True,True,False,True,False])
    def test_sample_failures_and_outbound_block(self):
        self.assertEqual(sample_call("/sample/unavailable")["status"],503)
        with self.assertRaises(ValueError):
            sample_call("https://example.com")
        with self.assertRaises(ValueError):
            sample_call("/sample/health","INVALID")
    def test_echo(self):
        self.assertEqual(sample_call("/sample/echo","POST",body="hello")["json"],{"method":"POST","body":"hello"})
