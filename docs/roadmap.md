# Roadmap

Podrobný backlog F-01 až F-45 a závazné podmínky jsou v kořenovém [AGENTS.md](../AGENTS.md). Tento soubor shrnuje milníky.

| Milník | Cíl | Výstup / exit criteria |
|---|---|---|
| M0 – Příprava | Projít oficiální dokumentaci a připravit vývojovou platformu | Zaznamenané verze zdrojů, vybraná deska a ověřený seznam periferií |
| M1 – Systém | Instalovat OS a ověřit základní rozhraní | Záznam `uname -a`, `iw list`, `ethtool`, síťových rozhraní a logů |
| M2 – Ověření rizik | Ověřit monitor mode, pásma, radiotap, injection, STA+AP a možnosti PHY | Vyplněné `docs/verification.md`; žádný předpoklad nesmí být prezentován jako ověřený |
| M3 – Jádro | Navrhnout kolektory, SQLite a jednotný JSON kontrakt | Architektura, schéma DB, testy parserů a safe-mode policy |
| M4 – Drátové MVP | Discovery, baseline, profily AutoTest, Ping/TCP, capture, iperf3 a reporty | Funkční testy na cílové platformě a lokální export |
| M5 – Wi-Fi/Bluetooth | Wi-Fi testy, mapa kanálů, roaming, Locate, capture, BLE | Ověřené limity rádia, regulační doména a druhý adaptér podle potřeby |
| M6 – Bezpečnost a dashboard | Problémový engine, Nmap, monitoring, reporty a dashboard | Aktivní testy chráněné safe mode a lokální přístup zabezpečený |
| M7 – Volitelné | Reflector/LANBERT, Proxmark5, vlastní HW | Samostatně ověřené prototypy; nesmí blokovat MVP |

## Pravidlo postupu

Milník se nepovažuje za dokončený jen proto, že existuje kód. Musí mít reprodukovatelné testy, zdokumentovaná omezení a důkaz běhu na cílové platformě.


## M7 – Volitelný wireless companion a pasivní survey (návrh)

- F-61 Passive Wireless Survey & Geotagged Export: pasivní Wi-Fi/BLE metadata + volitelný externí GNSS, lokální CSV/GeoJSON/WiGLE export, privacy-by-default.
- Prověřit ESP32-C5 pouze jako externí radio companion; žádný předpoklad interní podpory Flipper One ani 5 GHz/6 GHz/injection/souběžných režimů bez HW/driver testů.
- OUI enrichment a live PCAP workflow integrovat do F-10/F-15/F-23/F-27; nebudovat duplicitní scanner/capture engine.
- Skriptování řešit oficiálním FlipCTL Python/JavaScript runtime; UI, Core, SQLite a Safe Mode zůstávají společné.
- Vyloučeny jsou deauth, Evil Twin/captive credential portal, credential harvesting, beacon spam, Karma, WPA/WPA3 exploit a automatické připojování k cizím sítím.
- Exit criteria: konkrétní adaptér/GNSS ověřen na cílovém HW, pasivní režim prokazatelně nevysílá, lokální export a privacy controls otestovány. M7 nesmí blokovat M4–M6.


## M6/M7 – Wireless Security Research & Authorized Lab Testing (návrh)

Rozšířit F-26/F-27/F-39/F-41/F-44 o následující obranné moduly:
- F-62 Deauth/Disassoc Anomaly Detection – pasivní detekce a analýza management rámců, PMF/802.11w audit.
- F-63 Rogue AP & Evil Twin Detection – korelace SSID/BSSID/OUI/kanálu/RSN IE s baseline a evidence-based alerty.
- F-64 Captive Portal & Credential-Exposure Audit – kontrola TLS, domén, přesměrování a nezabezpečeného přenosu; výhradně syntetické testovací přihlašovací údaje.
- F-65 WPA3/PMF Configuration Assessment – audit parametrů a detekce známých rizik bez exploitace či obcházení autentizace.
- F-66 Authentication Resilience Assessment – kontrola politik, rate limitů a lockout konfigurace; offline analýza testovacích vzorků a simulace, nikoli online brute force.
- F-67 Beacon/RF Flood Anomaly Detection – pasivní detekce anomálií a offline syntetické testy, bez generování RF zahlcování.
- Laboratorní scénáře používají izolované prostředí, vlastní testovací zařízení, explicitní scope, potvrzení, timeout, stop a audit. Phishing, sběr skutečných hesel/tokenů, exploity, obcházení autentizace, automatizované hádání hesel a rušivé RF vysílání nejsou funkcemi produktu.
- Exit criteria: offline PCAP/syntetické testy, false-positive měření, ověřená detekce na cílovém HW, Safe Mode blokace a report s důkazy/jistotou/omezeními. Všechny položky jsou backlog, nikoli implementace.


## M6 – Wireless Lab Assessment Engine (software prototype)

- Implementováno `core/wireless_lab.py` pro offline analýzu normalizovaných Wi-Fi událostí a konfiguračních metadat; podrobnosti a CLI viz [docs/wireless-lab.md](wireless-lab.md).
- Připraveny standard-library unit testy v `tests/test_wireless_lab.py` a syntetický JSONL fixture.
- F-62 až F-67 jsou nyní částečně implementované jako obranná offline analýza; nejde o živý RF test ani o implementaci útoků.
- Exit gate: spustit testy/CI, měřit false positives na benigních a syntetických datech, ověřit datový kontrakt existujícího F-15/F-27 capture pipeline a až poté případně doplnit read-only adapter.
- HW Flipper One, MT7921AUN, monitor-mode metadata, radiotap a regulační limity zůstávají neověřené. Software testy nenahrazují fyzické ověření.
