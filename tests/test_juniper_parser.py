import unittest
from parsers.juniper import parse,is_junos
class JuniperTests(unittest.TestCase):
    def test_nested(self):
        raw='version 23.4R2;\nsecurity { policies { from-zone A to-zone B { policy test { match { application [ a b ]; } then { permit; } } } } }'
        self.assertTrue(is_junos(raw))
        rows,warnings=parse(raw)
        self.assertFalse(warnings)
        self.assertEqual(rows[-1]["Statement"],"permit")
        self.assertIn("policy test",rows[-1]["Path"])
    def test_inactive(self):
        rows,_=parse('system { inactive: services { ssh; } }')
        self.assertEqual(rows[0]["State"],"Inactive")
    def test_secret(self):
        rows,_=parse('system { encrypted-password "example"; }')
        self.assertNotIn("example",str(rows))
