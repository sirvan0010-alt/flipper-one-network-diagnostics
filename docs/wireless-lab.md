# Wireless Lab Assessment Engine

**Status:** implemented as an offline-only software prototype. Flipper One hardware and live-radio integration are not verified.

## Implemented scope

- **F-62:** counts repeated unprotected deauthentication/disassociation event metadata and reports PMF configuration gaps.
- **F-63:** compares AP observations with an operator-provided baseline using BSSID, SSID, channel and optional RSN fingerprint.
- **F-64:** audits captive-portal transport/origin metadata; it never fetches a portal or submits a form.
- **F-65:** assesses supplied PMF capability/requirement metadata.
- **F-66:** reviews rate-limit and lockout policy metadata; it never attempts logins or guesses passwords.
- **F-67:** flags beacon volume or BSSID diversity using configurable offline heuristics. Deauthentication and beacon thresholds are evaluated in rolling 60-second windows by default to avoid counting an entire long capture as one burst.

Reports use schema version 1.0 and include severity, confidence, evidence, recommendations and limitations.

## Run

From the repository root:

    python -m unittest discover -s tests -v
    python core/wireless_lab.py --input tests/fixtures/wireless-lab-events.jsonl
    python core/wireless_lab.py --input tests/fixtures/wireless-lab-events.jsonl --output report.json

Input is JSON Lines with timezone-aware ISO-8601 timestamps. Supported kinds: deauth, disassoc, beacon and ap_observation. Unknown fields are rejected, including credential-like fields.

## Safety contract

- No sockets, subprocesses, interface configuration, packet injection, RF transmission or active login attempts.
- No second scanner or capture engine; future integration must reuse F-15/F-27.
- No usernames, passwords, cookies, tokens, packet payloads or client identity inventory.
- Safe-mode and offline-only policy is mandatory.
- SSID/BSSID/OUI are indicators, not proof of malicious identity.
- Authentication assessment is configuration-only; portal assessment is metadata-only.

## Limitations and next gates

1. Input is normalized JSONL, not PCAP. An adapter may be added only after the existing capture API is verified.
2. Thresholds are heuristics; tune against representative benign and synthetic data and measure false positives.
3. RSN fingerprints must come from a trusted parser; this module only compares supplied values.
4. Captive portal and authentication results depend on supplied metadata.
5. MT7921AUN monitor-mode metadata, Flipper One hardware behavior, regulatory domain and performance remain unverified.
6. Unit tests do not constitute target-device validation. Record hardware evidence in docs/verification.md.
