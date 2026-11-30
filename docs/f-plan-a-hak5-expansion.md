# F-plán A – Hak5 a další zařízení: rozšířená funkční analýza

Status: návrh backlogu / technický benchmark. Nejde o potvrzení implementace.
Datum rešerše: 2026-11-30.
Navazuje na F-01 až F-45 v `AGENTS.md`; nové návrhy F-46 až F-57 jsou tam zapsány. Hardware Flipper One je prototyp a schopnosti je nutné ověřit na konkrétní revizi.

## Rozsah a princip

Cíl není slepě klonovat Hak5, ale rozšířit Flipper One o auditovatelné diagnostické workflow, které má smysl pro síťového technika. Každý modul musí mít:
- capability manifest (co umí a co neumí),
- hardwarové/driver závislosti,
- pasivní výchozí režim,
- jasný scope a potvrzení pro aktivní test,
- lokální výsledek a auditní metadata,
- testy a kritéria „done“.

## A. USB Rubber Ducky – úplný funkční inventář a safe implementace

Zkoumané oblasti:
- HID klávesnicová emulace a skriptované sekvence,
- jazyk skriptů a řízení toku,
- profil/recipe, verzování a opakovatelný běh,
- host OS/USB stav a diagnostika výsledku,
- uživatelské potvrzení a audit.

Do F-plánu se převádí jako **viditelné servisní HID recepty**: uživatel vybere scénář, přečte jeho akce, potvrdí spuštění a může běh přerušit. Scénáře mají být určeny pro vlastní zařízení a servisní automatizaci. Skryté spuštění, obcházení přihlášení, získávání oprávnění nebo exfiltrace nejsou součástí.

Hardwarová brána: AGENTS.md uvádí USB-C/USB-A jako host porty. To neprokazuje HID device/gadget podporu. Ověřit USB controller, role-switch/OTG, kernel gadget stack, port wiring a firmware. Pokud není device role podporována, HID musí být externí modul; software-only předpoklad se zamítá.

## B. Key Croc – kompletní koncept, bezpečně rozdělený

Funkční inventář konceptu Key Croc:
- inline USB pozice,
- rozpoznávání vstupních vzorů,
- trigger/event engine,
- pravidla a akce,
- volitelné vzdálené ovládání / payload workflow,
- provozní indikace a audit.

Převod do Flipper One:
- **převzít event/rule/action engine**, ale události musí být neobsahové: USB zařízení připojeno/odpojeno, interface vytvořen, link up/down, link speed změněna, test dokončen, baseline změněna;
- **nepřebírat** sběr a ukládání běžných stisků kláves, bufferování textu, rozpoznávání hesel/tokenů, skrytý keylogging ani exfiltraci;
- trigger nesmí spouštět skryté útočné payloady; každá akce musí být v seznamu a uživatelem autorizovaná.

Akceptace: testy pro event routing, duplicitní eventy, debounce, audit, vypnutí automatizace, žádná klávesová data v logu/DB/PCAP.

## C. O.MG Cable – úplný koncept, bezpečná modulární interpretace

Funkční inventář konceptu:
- aktivní elektronika uvnitř kabelu/adaptéru,
- více rozhraní/role,
- HID/USB emulace,
- řízení a konfigurace,
- možnost vzdálených funkcí.

Flipper One nepřebírá skrytý implantát, stealth, vzdálený skrytý shell ani automatické payloady. Přebírá pouze **modulární, fyzicky označené, dokumentované USB diagnostické rozhraní**. Každý modul musí oznámit ID, firmware, capabilities, potřebná oprávnění a způsob bezpečného odpojení. Kandidáti: USB Ethernet NIC, Wi-Fi monitor NIC, UART servisní adaptér, případně HID service module po ověření device role.

## D. WiFi Pineapple – kompletní workflow rozdělené na schopnosti

Pineapple není pouze deauth zařízení. Jeho funkční kategorie zahrnují:
1. pasivní Wi-Fi reconnaissance a vizualizaci AP/klientů,
2. AP/SSID/BSSID filtry a scope,
3. rogue AP / PineAP scénáře,
4. WPA/WPA Enterprise testovací workflow,
5. active management-frame injection včetně deauth,
6. automatizované kampaně, výsledky a reporty,
7. vzdálenou/cloudovou správu.

Pro Flipper One:
- převzít pasivní průzkum, AP/klient inventář, baseline, změny zabezpečení/kanálu, podezření na rogue AP, scope profily a lokální kampaně/reporty;
- neinterpretovat SSID stejné + BSSID jiné jako automatický rogue verdikt; mesh/multi-AP je běžný případ;
- nepřebírat phishingové captive portály, credential capture, automatické handshake capture/cracking ani skryté remote C2;
- deauth zařadit jako bezpečnostní téma a pasivní detektor/PMF audit, nikoli běžnou rušivou funkci AutoTestu.

## E. ESP32 Deauther vs. Hak5 WiFi Pineapple – benchmark

### Zvolený první referenční ESP32 projekt

[tesa-klebeband/ESP32-Deauther](https://github.com/tesa-klebeband/ESP32-Deauther) – README popisuje ESP32 s webovým rozhraním, skenováním okolních sítí, výběrem sítě/klientů, deauth funkcí a režimem „all networks“. README uvádí také omezení zastavení při režimu all-networks (nutný reset). Toto je **předběžné srovnání podle README**, nikoli audit zdrojového kódu ani laboratorní výsledek.

### Rozdíl proti Hak5

| Oblast | ESP32-Deauther (README) | Hak5 WiFi Pineapple (oficiální popis) | Co dává smysl pro Flipper One |
|---|---|---|---|
| Hardware/platforma | Jedno ESP32; konkrétní deska/anténa ovlivní dosah a stabilitu | Dedikovaná platforma, dual-band 2.4/5 GHz u Mark VII, app/workflow ekosystém | Nejprve ověřit MT7921AUN monitor mode a případný injection support; jedno rádio limituje simultánní role |
| Wi-Fi discovery | Sken a seznam sítí | Pokročilý průzkum a vztahy AP/klientů | Pasivní scan, BSSID/SSID/security/channel/RSSI a baseline |
| Deauth | Základní výběr cíle a odpojování klientů; README popisuje i plošný režim | Targeted active management-frame injection, deauth, scope filtry a kampaně | Primárně deauth detector, PMF audit a lab-only benchmark; žádné automatické rušení |
| Rogue AP | Není hlavním zaměřením tohoto konkrétního README | PineAP/rogue AP workflow a impersonace preferovaných sítí | Pasivní detekce anomálií; bez falešného captive portal phishingu |
| WPA / Enterprise | Základní ESP32 projekt nemá stejný workflow rozsah | WPA/WPA Enterprise attack workflow | Audit konfigurace, PMF, EAP server-certificate validation; bez získávání přihlašovacích údajů |
| Workflow/report | Jednoduché lokální web UI | Cílení, kampaně, reporty a širší platforma | Local Campaigns, Scope Profiles, JSON/HTML report |
| Bezpečnostní model | README disclaimer; technicky rušivá funkce | Produkt pro autorizované pentesty; active frame injection | Pasivní default, explicitní scope, potvrzení a izolovaná testovací laboratoř |

**Důležité technické omezení:** deauth rámce jsou management frames; ochrana PMF (802.11w) poskytuje integritu/ochranu robustních management rámců. Úspěch testu není garantován jen tím, že rádio podporuje monitor mode. Monitor mode ≠ injection; injection ≠ kompatibilita se všemi ovladači, kanály, šířkami nebo PMF sítí.

### Benchmark checklist (bez rušení cizích zařízení)

1. Zjistit přesný ESP32 repo commit, licenční podmínky, podporované ESP32 varianty a závislosti.
2. Zjistit přesnou Flipper One revizi, Wi-Fi čip, driver a firmware.
3. Ověřit monitor mode, radiotap, pásma/kanály a současný stav STA/AP.
4. Injection support evidovat jako neověřenou, dokud není potvrzená dokumentací driveru a testem v izolované lab síti.
5. Ověřit PMF indikace a zpracování deauth/disassoc eventů pasivně.
6. Porovnat GUI/workflow, target/scope, reporting, chybové stavy a možnost bezpečně stopnout test.
7. Testovat pouze vlastní AP a testovací klienty v RF/organizovaném scope; neprovádět plošné odpojování okolních sítí.
8. Výsledek zapsat do `docs/verification.md` s [ověřeno: zdroj+datum], [neověřeno] nebo [předpoklad].

## F. Další zařízení, která stojí za kontrolu

| Zařízení | Proč stojí za analýzu | Kandidátní přínos pro Flipper One | Omezení / rozhodnutí |
|---|---|---|---|
| **Packet Squirrel** | Inline síťová diagnostika, packet capture, routing/VPN workflow | Bezpečný lokální PCAP, link status, route/VPN testy | Částečně se překrývá F-15/F-16; žádný skrytý MitM |
| **Shark Jack** | Ethernet reconnaissance a automatizované recipes | Jednotlačítkový Wired Audit Recipe; většina funkcí může využít F-01/F-10/F-11 | Vyhodnotit duplicitu, spíše workflow než nový engine |
| **Bash Bunny** | Více USB rolí, HID + Ethernet/mass storage, scripting | Service-mode USB workflow a diagnostické recepty | USB device mode neověřen; bez skrytých payloadů |
| **Plunder Bug LAN Tap** | Fyzický přístup k pasivnímu síťovému tapu | Možný externí Ethernet capture modul | Vyžaduje samostatný hardware; RJ45 PHY Flipper One není plnohodnotný tap |
| **WiFi Pineapple Pager** | Handheld Wi-Fi assessment workflow | UX/recipe inspiration, stavové workflow a lokální reporty | Funkce posoudit proti již plánovaným Wi-Fi modulům; neklonovat útočné kampaně |
| **Screen Crab** | HDMI capture / obrazové evidence | Pouze externí HDMI capture, pokud je potřeba dokumentace | HDMI výstup Flipper One není HDMI capture vstup; onboard funkce NE |
| **Signal Owl** | RF/signals intelligence | Zvážit pouze pasivní RF monitor jako samostatný výzkum | Flipper One Wi-Fi/Bluetooth rádio není univerzální RF analyzátor; vyžaduje specifický RF hardware |
| **Malicious Cable Detector** | Detekce rizikových kabelů a USB periferií | USB device inventory, descriptor anomaly, bezpečnostní upozornění | Detekce založená na USB descriptors není spolehlivý důkaz benignity/škodlivosti; nutné přesně definovat scope |

## G. Priorita

1. **Vysoká:** F-49 pasivní AP anomaly/rogue detection, F-50 deauth detector + PMF audit, F-51 Wi-Fi assessment workflow.
2. **Střední:** F-47 USB event automation, F-54 Shark Jack recipes (pokud nejde o duplicitu), F-53 Packet Squirrel safe workflow.
3. **Hardware gate:** F-46 HID, F-48 USB modules, F-55 Bash Bunny-inspired USB roles, F-56 LAN tap.
4. **Odložit / externí HW:** F-57 Screen Crab HDMI capture, Signal Owl/RF spectrum.
5. **Neimplementovat:** skrytý keylogging, credential capture/exfiltration, stealth implant/C2, phishing portal a automatické deauth rušení cizích sítí.

## Zdroje

- Hak5 WiFi Pineapple Features: https://hak5.org/pages/wifi-pineapple-features
- Hak5 WiFi Pineapple product: https://shop.hak5.org/products/wifi-pineapple
- Hak5 product catalog / devices: https://shop.hak5.org/products
- ESP32-Deauther README: https://github.com/tesa-klebeband/ESP32-Deauther
- Espressif ESP32 Wi-Fi security / PMF: https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/wifi-security.html
- ESP32 Marauder (další reference; různé funkce závisí na konkrétní desce): https://github.com/Cyber-Engineering-McGill/ESP32-Marauder
- Deauth Sleuth (pasivní detekční inspirace): https://github.com/ATOMNFT/Deauth-Sleuth
- Hak5 Bash Bunny: https://shop.hak5.org/products/bash-bunny

## Neuzavřené body

- Uživatel může mít na mysli jiný ESP32 Deauther repository než tesa-klebeband/ESP32-Deauther. Tento je zvolen jako první referenční projekt; pokud dodá konkrétní URL, benchmark se doplní proti přesnému repozitáři/commit.
- Všechny hardware-specific schopnosti Flipper One zůstávají neověřené, dokud se neprovedou testy na konkrétní prototyp/revizi.
