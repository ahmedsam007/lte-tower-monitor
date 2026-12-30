"""Exercise both WR841HP interfaces without connecting to a router."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import devices


MAC = "AA-BB-CC-00-00-07"
IP = "192.168.1.107"


class LimitsTest(unittest.TestCase):
    def setUp(self):
        self.tp = devices.TPLink("router", "admin", "x")
        self.v3 = True
        self.on = False
        self.rule = None
        self.writes = []
        self.logins = 0
        self.expired = False
        self.tp._request = self.request
        for mock in (
            patch.object(devices, "POLLER", SimpleNamespace(tp=self.tp)),
            patch.object(devices, "log_action"),
            patch.dict(devices.STATE, devices={MAC: {"ip": IP, "name": "Phone"}}),
        ):
            mock.start()
            self.addCleanup(mock.stop)

    def request(self, path, referer=None):
        if path == "/":
            if not self.v3:
                return 401, ""
            return 200, ('TL-WR841HP <form action="/userRpm/LoginRpm.htm">'
                         'var httpAutErrorArray = new Array(3, 1, "http://router", 0,0 );')
        if path == "/userRpm/LoginRpm.htm?Save=Save":
            self.assertTrue(self.v3)
            self.logins += 1
            return 200, f'window.parent.location.href = "http://router/token{self.logins}/userRpm/Index.htm";'
        base = f"/token{self.logins}/userRpm/" if self.v3 else "/userRpm/"
        self.assertTrue(path.startswith(base))
        self.assertEqual(referer, base + "MenuRpm.htm")
        if self.expired:
            self.expired = False
            return 200, 'window.parent.document.cookie="Authorization=;path=/";'
        uri = urlsplit(path[len(base):])
        q = {k: v[0] for k, v in parse_qs(uri.query).items()}
        if "Save" in q or "Del" in q:
            self.writes.append(q)
        if uri.path == "FixMapCfgRpm.htm":
            return 200, (f'var dhcpList = new Array("{MAC}", "{IP}", 1, 0,0 );'
                         'var DHCPStaticPara = new Array(1, 0, 1, 3, 8, 0, 0,0 );')
        if uri.path == "QoSCfgRpm.htm":
            if "Save" in q:
                self.on = q["QoSCtrl"] == "1"
            return 200, f'var QoSCfgPara = new Array({int(self.on)}, 512, 2048, 0, 0, 0, 100000, 0,0 );'
        self.assertEqual(uri.path, "QoSRuleListRpm.htm")
        if "Del" in q:
            self.assertEqual(q["Del"], "101")
            self.rule = None
        if "Save" in q:
            self.assertEqual(q["curEditId"], "101" if self.rule else "0")
            self.assertEqual(q["start_ip_addr"], IP)
            self.assertEqual(q["end_ip_addr"], IP)
            self.assertEqual(q["enable"], "true")
            self.rule = (q["max_down_band_width"], q["max_up_band_width"])
        data = f'101, "{IP}", 0, {self.rule[1]}, 0, {self.rule[0]}, 0, 1,' if self.rule else ""
        return 200, (f'var QoSRuleListArray = new Array({data} 0,0 );'
                     f'var QoSRuleListParam = new Array(1, 1, {int(bool(data))}, 8, 8, 1, 0,0 );')

    def test_missing_dhcp_leases(self):
        self.tp.v3 = True
        other = "AA-BB-CC-00-00-08"
        taken = "AA-BB-CC-00-00-09"
        page = ('var arpClientDyn = new Array(4, 3, 1, 0,0 );'
                f'var arpClientListDyn = new Array(0, "{MAC}", "{IP}", '
                f'0, "{other}", "192.168.1.108", 0, "{taken}", "192.168.1.100", '
                '0, "AA-BB-CC-00-00-10", "192.168.1.110", 0,0 );')
        with patch.object(self.tp, "get", return_value=page) as get:
            clients = []
            self.tp.add_missing_stations(clients, {MAC: 10})
            self.assertEqual([c["ip"] for c in clients], [IP])
            get.assert_called_once_with("LanArpBindingListRpm.htm")
            clients = [{"mac": MAC, "ip": "192.168.1.100", "name": "Phone"}]
            self.tp.add_missing_stations(clients, {MAC: 10, other: 20, taken: 30})
            self.assertEqual([c["ip"] for c in clients], ["192.168.1.100", "192.168.1.108"])
            self.tp.v3 = False
            get.reset_mock()
            self.tp.add_missing_stations([], {MAC: 10})
            get.assert_not_called()

    def test_invalid_caps_do_not_change_settings(self):
        for down, up in [(0, 0), (-1, 10), (1, 100001)]:
            with self.assertRaises(ValueError):
                devices.do_limit(MAC, down, up)
        self.assertEqual(self.writes, [])

    def test_expiry_does_not_replay_a_write(self):
        self.tp.qos()
        self.expired = True
        with self.assertRaisesRegex(RuntimeError, "login rejected"):
            self.tp.add_qos_rule(IP, 100, 0)
        self.assertEqual(self.logins, 1)
        self.assertEqual(self.writes, [])

    def test_v3(self):
        devices.do_limit(MAC, 0, 750)
        self.assertEqual(self.rule, ("0", "750"))
        self.assertEqual(self.writes[-1]["up_bandWidth"], "100000")
        self.expired = True
        devices.do_limit(MAC, 3500, 0)
        self.assertEqual(self.rule, ("3500", "0"))
        devices.do_limit(MAC, 1200, 600)
        self.assertEqual(self.rule, ("1200", "600"))
        self.assertEqual(self.logins, 2)
        self.assertFalse(any("Del" in q for q in self.writes))
        devices.do_unlimit(MAC)
        self.assertIsNone(self.rule)

    def test_old_firmware(self):
        self.v3 = False
        devices.do_limit(MAC, 1000, 500)
        self.assertEqual(self.rule, ("1000", "83"))
        self.assertEqual(self.logins, 0)
        self.assertEqual(self.writes[-1]["up_bandWidth"], "10000")
        with self.assertRaises(ValueError):
            devices.do_limit(MAC, 0, 500)


if __name__ == "__main__":
    unittest.main()
