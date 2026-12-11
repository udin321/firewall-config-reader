import unittest
from tsf.connection_view import conversations
from tsf.connection_correlation import trace_index,candidates
class ExtendedTests(unittest.TestCase):
    def test_icmp(self):
        rows=[{"File":"a","Line":1,"Timestamp":"","Text":"port1 in 192.0.2.1 -> 192.0.2.2: icmp echo request"}]
        self.assertEqual(conversations(rows)[0]["Protocol"],"ICMP")
    def test_v6(self):
        rows=[{"File":"a","Line":1,"Timestamp":"","Text":"port1 in 2001:db8::1.1234 -> 2001:db8::2.443: syn seq 1"}]
        self.assertEqual(conversations(rows)[0]["Protocol"],"TCP")
    def test_time(self):
        rows=[{"File":"debug","Trace":"1","Text":"proto=6 192.0.2.1:1234->192.0.2.2:443","Timestamp":"2026-01-01 00:00:03"}]
        g={"Protocol":"TCP","Endpoint A":"192.0.2.1.1234","Endpoint B":"192.0.2.2.443","Events":[{"Timestamp":"2026-01-01 00:00:01"}]}
        self.assertEqual(candidates(g,trace_index(rows))[0]["Nearest seconds"],2)
