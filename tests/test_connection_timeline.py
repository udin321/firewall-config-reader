import unittest
from tsf.connection_view import conversations
class TimelineTests(unittest.TestCase):
    def test_direction_and_sequence(self):
        def row(n,t):
            return {"Text":t,"File":"sample.txt","Line":n,"Timestamp":""}
        result=conversations([row(2,"port2 out 192.0.2.2.443 -> 192.0.2.1.1234: syn ack 11"),row(1,"port1 in 192.0.2.1.1234 -> 192.0.2.2.443: syn seq 10")])[0]
        self.assertEqual(result["Events"][0]["Sequence"],10)
        self.assertEqual(result["Forward observations"],1)
        self.assertEqual(result["Reverse observations"],1)
