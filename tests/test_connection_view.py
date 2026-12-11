import unittest
from tsf.connection_view import conversations
class ConnectionTest(unittest.TestCase):
    def test_partial(self):
        rows=[{"File":"lab","Line":1,"Timestamp":"","Text":"0.1 port1 in 192.0.2.1.1234 -> 198.51.100.2.443: syn"}]
        self.assertEqual(conversations(rows)[0]["State"],"Partial handshake evidence")

    def test_udp_interface_and_reply(self):
        rows = [
            {"File":"lab","Line":1,"Timestamp":"0.1","Text":"0.1 port1 in 192.0.2.1.1234 -> 198.51.100.2.53: udp 20"},
            {"File":"lab","Line":2,"Timestamp":"0.2","Text":"0.2 wan1 in 198.51.100.2.53 -> 192.0.2.1.1234: udp 30"},
        ]
        group = conversations(rows)[0]
        self.assertEqual(group["Protocol"], "UDP")
        self.assertEqual(group["State"], "Bidirectional traffic observed")
        self.assertEqual(group["Events"][0]["Interface"], "port1")
        self.assertEqual(group["Events"][0]["Direction"], "in")

    def test_protocol_separation(self):
        rows = [
            {"File":"lab","Line":1,"Timestamp":"","Text":"0.1 port1 in 192.0.2.1.1234 -> 198.51.100.2.443: syn"},
            {"File":"lab","Line":2,"Timestamp":"","Text":"0.2 port1 in 192.0.2.1.1234 -> 198.51.100.2.443: udp 20"},
        ]
        self.assertEqual({g["Protocol"] for g in conversations(rows)}, {"TCP", "UDP"})
