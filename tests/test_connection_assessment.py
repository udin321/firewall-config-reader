import unittest
from tsf.connection_assessment import assess
class AssessmentTests(unittest.TestCase):
    def test_matching_sequence(self):
        def e(a,b,f,s,k,n): return {"Source":a,"Destination":b,"Flags":f,"Sequence":s,"Acknowledgment":k,"Line":n}
        rows=[e("a","b","syn",10,None,1),e("b","a","ack, syn",20,11,2),e("a","b","ack",11,21,3)]
        self.assertEqual(assess(rows)["Sequence validation"],"Matching handshake sequence values observed")
        rows[-1]["Acknowledgment"]=99
        self.assertEqual(assess(rows)["Sequence validation"],"Not established from available evidence")
