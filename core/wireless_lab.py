"""Offline-only defensive wireless metadata analyzer. No sockets, subprocesses or RF transmission."""
from __future__ import annotations
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Sequence
import argparse, json, sys

SCHEMA_VERSION = "1.0"

class PolicyError(RuntimeError):
    pass

@dataclass(frozen=True)
class LabPolicy:
    safe_mode: bool = True
    offline_only: bool = True
    def authorize(self, operation: str) -> None:
        if operation != "offline_analysis" or not self.safe_mode or not self.offline_only:
            raise PolicyError("Only safe-mode offline analysis is implemented.")

def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return parsed.astimezone(timezone.utc)

@dataclass(frozen=True)
class WirelessEvent:
    timestamp: str
    kind: str
    bssid: str | None = None
    ssid: str | None = None
    channel: int | None = None
    protected: bool | None = None
    rsn_fingerprint: str | None = None
    source: str = "offline"
    synthetic: bool = False
    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "WirelessEvent":
        allowed = set(cls.__dataclass_fields__)
        extra = set(value) - allowed
        if extra:
            raise ValueError("unsupported event fields: " + ", ".join(sorted(extra)))
        item = cls(**dict(value))
        parse_time(item.timestamp)
        if item.kind not in {"deauth", "disassoc", "beacon", "ap_observation"}:
            raise ValueError("unsupported event kind")
        if item.source != "offline":
            raise ValueError("only offline events are accepted")
        if item.channel is not None and not 1 <= int(item.channel) <= 233:
            raise ValueError("invalid channel")
        return item

@dataclass(frozen=True)
class APBaseline:
    bssid: str
    ssid: str
    channel: int | None = None
    rsn_fingerprint: str | None = None

@dataclass(frozen=True)
class PMFConfiguration:
    capable: bool | None
    required: bool | None

@dataclass(frozen=True)
class PortalObservation:
    uses_https: bool
    certificate_valid: bool
    form_action_https: bool
    form_action_same_origin: bool
    redirects_cross_origin: bool = False

@dataclass(frozen=True)
class AuthenticationPolicy:
    rate_limit_enabled: bool | None
    lockout_enabled: bool | None
    max_failures_before_lockout: int | None = None
    lockout_minutes: int | None = None

@dataclass
class Finding:
    finding_id: str
    category: str
    severity: str
    confidence: str
    title: str
    evidence: dict[str, Any] = field(default_factory=dict)
    recommendation: str = ""
    limitations: list[str] = field(default_factory=list)

@dataclass
class AnalysisReport:
    schema_version: str
    generated_at: str
    mode: str
    event_count: int
    findings: list[Finding]
    notes: list[str]
    def to_dict(self) -> dict[str, Any]:
        return {"schema_version": self.schema_version, "generated_at": self.generated_at,
                "mode": self.mode, "event_count": self.event_count,
                "findings": [asdict(x) for x in self.findings], "notes": self.notes}

class WirelessLabAnalyzer:
    def __init__(self, policy: LabPolicy | None = None, deauth_threshold: int = 5,
                 beacon_threshold: int = 100, unique_bssid_threshold: int = 20,
                 deauth_window_seconds: int = 60, beacon_window_seconds: int = 60):
        self.policy = policy or LabPolicy()
        self.deauth_threshold = deauth_threshold
        self.beacon_threshold = beacon_threshold
        self.unique_bssid_threshold = unique_bssid_threshold
        self.deauth_window_seconds = deauth_window_seconds
        self.beacon_window_seconds = beacon_window_seconds
        if min(deauth_threshold, beacon_threshold, unique_bssid_threshold,
               deauth_window_seconds, beacon_window_seconds) < 1:
            raise ValueError("thresholds and windows must be positive")

    def analyze(self, events: Iterable[WirelessEvent | Mapping[str, Any]], *,
                baseline: Sequence[APBaseline] = (), pmf: PMFConfiguration | None = None,
                portal: PortalObservation | None = None,
                auth_policy: AuthenticationPolicy | None = None) -> AnalysisReport:
        self.policy.authorize("offline_analysis")
        rows = [x if isinstance(x, WirelessEvent) else WirelessEvent.from_mapping(x) for x in events]
        findings = self._management(rows, pmf) + self._aps(rows, baseline) + self._beacons(rows)
        if portal is not None: findings += self._portal(portal)
        if auth_policy is not None: findings += self._auth(auth_policy)
        return AnalysisReport(SCHEMA_VERSION, datetime.now(timezone.utc).isoformat(),
            "offline-analysis", len(rows), findings, [
                "No network interfaces were opened and no packets were transmitted.",
                "Findings are indicators for human review, not proof of malicious activity.",
                "No credentials, cookies, tokens, packet payloads or client identities are accepted."
            ])

    def _management(self, rows, pmf):
        grouped = defaultdict(list)
        for x in rows:
            if x.kind in {"deauth", "disassoc"} and x.bssid:
                grouped[x.bssid.lower()].append(x)
        out = []
        for bssid, records in grouped.items():
            ordered = sorted((x for x in records if x.protected is False),
                             key=lambda x: parse_time(x.timestamp))
            best_window = []
            left = 0
            for right, current in enumerate(ordered):
                while (parse_time(current.timestamp) - parse_time(ordered[left].timestamp)).total_seconds() > self.deauth_window_seconds:
                    left += 1
                candidate = ordered[left:right + 1]
                if len(candidate) > len(best_window):
                    best_window = candidate
            unprotected = best_window
            if len(best_window) >= self.deauth_threshold:
                out.append(Finding("WLS-001", "management-frame-anomaly", "high", "medium",
                    "Repeated unprotected deauthentication/disassociation events",
                    {"bssid": bssid, "event_count": len(best_window), "unprotected_count": len(unprotected),
                     "window_seconds": self.deauth_window_seconds,
                     "first_seen": best_window[0].timestamp, "last_seen": best_window[-1].timestamp,
                     "event_types": dict(Counter(x.kind for x in best_window))},
                    "Correlate with AP/client logs, RF conditions and PMF configuration.",
                    ["Offline counts do not establish intent or prove denial of service."]))
        if pmf and pmf.required is False:
            out.append(Finding("WLS-002", "wireless-configuration", "medium", "high",
                "Protected Management Frames are not required",
                {"pmf_capable": pmf.capable, "pmf_required": pmf.required},
                "Where compatibility permits, configure PMF as required and validate interoperability.",
                ["Based on supplied configuration metadata, not a live negotiation."]))
        elif pmf and pmf.required is None:
            out.append(Finding("WLS-002", "wireless-configuration", "info", "low",
                "PMF requirement could not be determined",
                {"pmf_capable": pmf.capable, "pmf_required": None},
                "Collect authoritative WLAN configuration or RSN information.",
                ["Missing metadata is not evidence that PMF is disabled."]))
        return out

    def _aps(self, rows, baseline):
        known = {x.bssid.lower(): x for x in baseline}
        ssids = defaultdict(set)
        for x in baseline: ssids[x.ssid].add(x.bssid.lower())
        grouped = defaultdict(list)
        for x in rows:
            if x.kind in {"beacon", "ap_observation"} and x.bssid:
                grouped[x.bssid.lower()].append(x)
        out = []
        for bssid, records in grouped.items():
            latest = max(records, key=lambda x: parse_time(x.timestamp))
            expected = known.get(bssid)
            reason = None; confidence = "low"
            if expected is None and latest.ssid in ssids:
                reason, confidence = "same-SSID-new-BSSID", "medium"
            elif expected and expected.rsn_fingerprint and latest.rsn_fingerprint and expected.rsn_fingerprint != latest.rsn_fingerprint:
                reason, confidence = "RSN-fingerprint-changed", "high"
            if expected and expected.channel and latest.channel and expected.channel != latest.channel:
                reason = reason or "channel-changed"
            if reason:
                out.append(Finding("WLS-003", "ap-baseline-deviation", "medium", confidence,
                    "Access point differs from approved baseline",
                    {"bssid": bssid, "ssid": latest.ssid, "reason": reason,
                     "observed_channel": latest.channel, "baseline_channel": expected.channel if expected else None},
                    "Verify the AP through physical/controller inventory before classifying it as rogue.",
                    ["SSID, BSSID and OUI are indicators only; spoofing and legitimate changes can cause deviations."]))
        return out

    def _beacons(self, rows):
        beacons = sorted((x for x in rows if x.kind == "beacon"),
                         key=lambda x: parse_time(x.timestamp))
        left = 0
        best_count = 0
        best_bssids = set()
        best_window = []
        for right, current in enumerate(beacons):
            while (parse_time(current.timestamp) - parse_time(beacons[left].timestamp)).total_seconds() > self.beacon_window_seconds:
                left += 1
            candidate = beacons[left:right + 1]
            candidate_bssids = {x.bssid.lower() for x in candidate if x.bssid}
            if len(candidate) > best_count or (len(candidate) == best_count and len(candidate_bssids) > len(best_bssids)):
                best_count, best_bssids, best_window = len(candidate), candidate_bssids, candidate
        if best_count < self.beacon_threshold and len(best_bssids) < self.unique_bssid_threshold: return []
        return [Finding("WLS-004", "wireless-density-anomaly", "medium", "low",
            "Unusually high beacon volume or BSSID diversity in a time window",
            {"beacon_count": best_count, "unique_bssid_count": len(best_bssids),
             "window_seconds": self.beacon_window_seconds,
             "first_seen": best_window[0].timestamp, "last_seen": best_window[-1].timestamp},
            "Compare with a time-matched baseline, channel utilization and AP inventory.",
            ["Configurable heuristics; dense venues can trigger benign alerts."])]

    def _portal(self, p):
        issues = []
        if not p.uses_https: issues.append("portal-not-https")
        if not p.certificate_valid: issues.append("certificate-invalid-or-unverified")
        if not p.form_action_https: issues.append("form-action-not-https")
        if not p.form_action_same_origin: issues.append("form-action-cross-origin")
        if p.redirects_cross_origin: issues.append("cross-origin-redirect")
        if not issues: return []
        return [Finding("WLS-005", "portal-security-metadata",
            "high" if not p.uses_https or not p.form_action_https else "medium", "high",
            "Captive portal metadata indicates transport or origin risk",
            {"issues": issues}, "Use valid HTTPS; keep form actions same-origin and review redirects.",
            ["Metadata-only: no portal is fetched and no credentials are submitted."])]

    def _auth(self, p):
        issues = []
        if p.rate_limit_enabled is False: issues.append("rate-limit-disabled")
        if p.lockout_enabled is False: issues.append("lockout-disabled")
        if p.max_failures_before_lockout is not None and p.max_failures_before_lockout > 10: issues.append("high-failure-threshold")
        if p.lockout_minutes is not None and p.lockout_minutes < 1: issues.append("lockout-duration-too-short")
        if not issues: return []
        return [Finding("WLS-006", "authentication-policy", "medium", "medium",
            "Authentication policy may have weak abuse-resistance controls",
            {"issues": issues}, "Review rate limits, progressive delays, lockout thresholds and recovery.",
            ["Policy metadata only; no login attempts or password guesses are performed."])]

def load_jsonl(path: str) -> list[WirelessEvent]:
    result = []
    with open(path, encoding="utf-8") as handle:
        for n, line in enumerate(handle, 1):
            if not line.strip() or line.lstrip().startswith("#"): continue
            try: result.append(WirelessEvent.from_mapping(json.loads(line)))
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                raise ValueError(f"{path}:{n}: {exc}") from exc
    return result

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline-only wireless metadata analyzer")
    parser.add_argument("--input", required=True, help="Local JSONL file")
    parser.add_argument("--output", help="Optional local JSON report path")
    args = parser.parse_args(argv)
    try:
        report = WirelessLabAnalyzer().analyze(load_jsonl(args.input)).to_dict()
        rendered = json.dumps(report, indent=2, ensure_ascii=False)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as handle: handle.write(rendered + "\n")
        else: print(rendered)
        return 0
    except (OSError, ValueError, PolicyError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2

if __name__ == "__main__":
    raise SystemExit(main())
