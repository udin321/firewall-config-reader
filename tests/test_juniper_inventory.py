import unittest
from parsers.juniper import parse
from parsers.juniper_inventory import policies,interfaces,zones
class InventoryTests(unittest.TestCase):
    def test_policy(self):
        rows,_=parse("security { policies { from-zone A to-zone B { policy example { match { source-address any; destination-address demo; application junos-https; } then { permit; log { session-close; } } } } } }")
        p=policies(rows)[0]
        self.assertEqual(p["Action"],"permit")
        self.assertEqual(p["From zone"],"A")
        self.assertEqual(p["Logging"],"session-close")
    def test_interfaces(self):
        rows,_=parse("interfaces { reth0 { unit 0 { family inet { address 192.0.2.1/24; } } } }")
        self.assertEqual(interfaces(rows)[0]["Interface"],"reth0")
