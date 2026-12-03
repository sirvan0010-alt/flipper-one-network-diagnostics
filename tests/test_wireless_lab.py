import unittest
from core.wireless_lab import (
    APBaseline, AuthenticationPolicy, LabPolicy, PMFConfiguration, PolicyError,
    PortalObservation, WirelessEvent, WirelessLabAnalyzer,
)

def ev(kind, bssid="aa:bb:cc:dd:ee:ff", **kw):
    return WirelessEvent("2026-12-03T12:00:00Z", kind, bssid=bssid, ssid="LabNet",
                         source="offline", **kw)

class WirelessLabTests(unittest.TestCase):
    def setUp(self):
        self.a = WirelessLabAnalyzer(deauth_threshold=3, beacon_threshold=5, unique_bssid_threshold=4)

    def test_unprotected_management_burst(self):
        r = self.a.analyze([ev("deauth", protected=False) for _ in range(3)])
        self.assertIn("WLS-001", [x.finding_id for x in r.findings])

    def test_management_events_outside_window_are_not_burst(self):
        rows = [
            WirelessEvent("2026-12-03T12:00:00Z", "deauth", bssid="aa:bb:cc:dd:ee:ff", protected=False),
            WirelessEvent("2026-12-03T12:02:00Z", "deauth", bssid="aa:bb:cc:dd:ee:ff", protected=False),
            WirelessEvent("2026-12-03T12:04:00Z", "deauth", bssid="aa:bb:cc:dd:ee:ff", protected=False),
        ]
        self.assertNotIn("WLS-001", [x.finding_id for x in self.a.analyze(rows).findings])

    def test_pmf_not_required(self):
        r = self.a.analyze([], pmf=PMFConfiguration(True, False))
        self.assertIn("WLS-002", [x.finding_id for x in r.findings])

    def test_new_bssid_same_ssid_is_indicator(self):
        base = [APBaseline("00:11:22:33:44:55", "LabNet", 6, "rsn-a")]
        r = self.a.analyze([ev("ap_observation", bssid="00:11:22:33:44:66", channel=6)],
                           baseline=base)
        f = next(x for x in r.findings if x.finding_id == "WLS-003")
        self.assertEqual(f.confidence, "medium")

    def test_changed_rsn(self):
        base = [APBaseline("aa:bb:cc:dd:ee:ff", "LabNet", 6, "rsn-a")]
        r = self.a.analyze([ev("beacon", channel=6, rsn_fingerprint="rsn-b")], baseline=base)
        self.assertIn("WLS-003", [x.finding_id for x in r.findings])

    def test_beacon_density(self):
        rows = [ev("beacon", bssid=f"00:00:00:00:00:{i:02x}") for i in range(5)]
        self.assertIn("WLS-004", [x.finding_id for x in self.a.analyze(rows).findings])

    def test_portal_metadata_only(self):
        p = PortalObservation(False, False, False, False, True)
        f = next(x for x in self.a.analyze([], portal=p).findings if x.finding_id == "WLS-005")
        self.assertIn("portal-not-https", f.evidence["issues"])

    def test_auth_policy(self):
        p = AuthenticationPolicy(False, False, 20, 0)
        self.assertIn("WLS-006", [x.finding_id for x in self.a.analyze([], auth_policy=p).findings])

    def test_unknown_credential_field_rejected(self):
        with self.assertRaises(ValueError):
            WirelessEvent.from_mapping({"timestamp":"2026-12-03T12:00:00Z","kind":"beacon","password":"x"})

    def test_live_operation_rejected(self):
        with self.assertRaises(PolicyError):
            LabPolicy().authorize("transmit_deauth")

    def test_safe_mode_required(self):
        with self.assertRaises(PolicyError):
            LabPolicy(safe_mode=False).authorize("offline_analysis")

if __name__ == "__main__": unittest.main()
