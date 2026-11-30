# Hak5 zařízení – co Flipper One zvládne bez dalšího HW

Datum: 2026-11-30
Status: capability mapping / doporučení k backlogu. Nejde o hardware test.

## Shrnutí

Při současné projektové specifikaci (Flipper One prototyp, Linux, dvě 1GbE RJ45, MT7921AUN Wi-Fi 6E, USB porty deklarované jako host) je největší přínos **workflow a integrace**, nikoli kopírování jednotlivých low-level funkcí Hak5.

Bez přídavného hardware lze prioritně převzít:
- diagnostic recipes / scénáře nad již plánovanými F funkcemi,
- interaktivní výsledky, stavové indikace, profiles, lokální report a historie,
- dvouportový connectivity/VLAN/ACL test,
- bezpečné režimy bridge/block/isolate pouze pokud jsou stávající dva porty skutečně použitelné jako inline cesta a test projde fail-safe ověřením,
- USB inventory/descriptor triage pro zařízení, která se enumerují a jsou viditelná host stacku.

Nelze software-only plnohodnotně převzít:
- Plunder Bug: fyzický USB Ethernet LAN tap / pasivní kopie provozu na samostatném USB hostu,
- Bash Bunny/Rubber Ducky device-mode emulaci, pokud Flipper USB porty podporují pouze host role,
- O.MG/MCD analogovou detekci skrytého mikrořadiče v kabelu,
- Pineapple dual-radio simultánní workflow, pokud Flipper má pouze jedno interní rádio.

## 1. Packet Squirrel Mark II

Oficiální feature list zahrnuje inline deployment se dvěma Ethernet porty, PCAP capture, Gatekeeper (toggle network access), dynamic TCP proxy, port/stream termination, DNS manipulation/sinkhole, VPN (OpenVPN/WireGuard), skriptování DuckyScript/Bash/Python a přepínání payloadů. Hak5 uvádí 2 Ethernet rozhraní a USB host. Zdroje: [Packet Squirrel Mark II](https://hak5.org/products/packet-squirrel-mark-ii), [official payload repo](https://github.com/hak5/packetsquirrel-payloads).

### Mapování na stávající F plán

| Packet Squirrel funkce | Stávající F | Bez dalšího HW? | Doporučení |
|---|---|---|---|
| PCAP sniffing | F-15, F-16 | ANO, pokud capture interface/inline cesta funguje | Ne nový collector. Přidat capture recipes: start/stop, BPF filter presets, ring buffer/size limit, metadata, export a live status. |
| Inline bridge | F-16 | ČÁSTEČNĚ – dvě RJ45 jsou v projektu uvedeny, bridge/driver path musí být ověřena | Upřesnit F-16 na explicitní L2 bridge, forwarding state, counters, capture/mirror a safe rollback. |
| Gatekeeper / access toggle | F-16, F-44 | ČÁSTEČNĚ | Převzít jako visible link/forwarding gate pouze s potvrzením, fail-safe a indikací; default nikdy neodpojuje provoz. |
| NAT / routed inline | F-13, F-16 | Pravděpodobně software-only, ale vyžaduje konfiguraci a testy | Není MVP; přidat jako optional inline routing profile po bridge stability. |
| VPN WireGuard/OpenVPN | F-42/F-41, platform | ANO jako Linux software, ale ne nutně bezpečné v transparent bridge režimu | Převzít jako explicitní management/diagnostic VPN profile; žádný skrytý remote access/C2. |
| DNS sinkhole/spoof | žádný přímý F | Software možný, ale traffic manipulation | Nepřidávat do běžného AutoTestu. Bezpečná alternativa: DNS test, resolver validation, controlled local test profile pouze v izolované lab. |
| Dynamic proxy / TCP intercept | F-15/F-16 | Software možný, ale aktivní MitM a sběr dat | Ne pro základní diagnostiku. Pouze autorizovaný, transparentní proxy test s explicitním scope a minimalizací dat, pokud bude později potřeba. |
| Killport/killstream/RST | žádný přímý F | Software možný | Nezařazovat do běžné diagnostiky; ruší spojení a může poškodit provoz. |

### Co skutečně přidat

Ne nový capture engine, ale **F-15/F-16 recipe layer**:
- capture recipe: rozhraní, filtr, snaplen, délka/limit, lokální soubor, automatický stop,
- inline status: port A/B link, bridge state, packet/byte counters, drops/errors,
- transparentní „test gate“: uživatel jasně vidí, že provoz bude blokován,
- fail-safe: při pádu UI/daemon se obnoví předem zvolený stav; default nesmí bez souhlasu odpojit síť,
- report propojený s F-39/F-40.

## 2. Shark Jack / Shark Jack Display

Hak5 uvádí Linux + Bash/DuckyScript payloady, network recon, on-device live results, profily a SharkLink. SharkLink používá dvě Shark Jack Display jednotky pro ověření konektivity mezi síťovými porty a VLAN segmentation/firewall/ACL/end-to-end visibility. Zdroje: [Shark Jack](https://shop.hak5.org/products/shark-jack), [Shark Jack Display/SharkLink](https://hak5.org/products/shark-jack-display).

### Mapování

| Funkce | Stávající F | Bez dalšího HW? | Doporučení |
|---|---|---|---|
| Fast network scan / recon | F-10, F-11, F-34 | ANO | Duplicitní kolektor; přidat jen rychlý recipe a scope/consent. |
| On-device live results | F-39, F-41 | ANO | Převzít: progress, live event stream, PASS/FAIL, detail po dokončení. |
| Payload profiles | F-02, F-43 | ANO | Převzít do existujících profilů, ne nový systém. |
| SharkLink port-to-port | F-01/F-05/F-08/F-13; F-18 je ale jiný throughput test | ANO pro jeden Flipper se dvěma porty, pokud hardware/driver podporuje současné porty | Přidat do F-02/F-13 **Dual-port Path & Segmentation Test**: port A ↔ port B test, VLAN/tag check, DHCP reachability, ACL path, expected/observed path. |
| USB-C serial live shell | F-42/console | Není potřeba další HW pro Flipper; USB serial role/port host/device ověřit | Není nová síťová funkce. |
| RGB/OLED feedback | displej/LED UI | Flipper má vlastní malé monochromatické UI | Převzít stavové priority, ne hardware. |
| Cloud C² | F-41/F-42 | NE podle projektu (cloud prohibited) | Nepřebírat; lokální dashboard. |

### Nejlepší nová funkce bez hardware

**Dual-Port Connectivity / Segmentation Test** – nejzajímavější workflow rozšíření, ale ne automaticky plnohodnotný SharkLink. Flipper One má dvě RJ45, takže může ověřit linky, bridge path, VLAN tagging a provoz mezi porty, pokud současný hardware/driver dovolí oba porty aktivně použít. Samotné dvě rozhraní však nenahrazují dva nezávislé testery: end-to-end ACL/firewall test vyžaduje skutečný peer/receiver na vzdálené straně (nebo druhou testovací jednotku). Bez peeru reportovat jen „local path/link validated“, ne „ACL validated“. Výsledky musí rozlišovat:
- link up/down na obou portech,
- VLAN tag/untag a VLAN ID,
- L2 neighbor/LLDP,
- DHCP/DNS/gateway z portu A a B,
- cílový ping/TCP z obou stran,
- očekávaná a skutečná reachability,
- případně throughput přes F-17, ne zaměňovat s SharkLink connectivity.

## 3. Bash Bunny

Hak5 popisuje více USB personality/attack modes (HID, storage, Ethernet, serial), multi-vector kombinace, switch-selected payloads, LED, scripting, serial shell, storage a BLE remote trigger/geofencing. Jeho USB emulace a network hijacking jsou založené na device-side USB rolích. Zdroje: [Bash Bunny product](https://shop.hak5.org/products/bash-bunny), [features](https://shop.hak5.org/pages/bash-bunny-features).

| Funkce | Stávající F | Bez dalšího HW? | Doporučení |
|---|---|---|---|
| Multi-mode USB emulation | F-46/F-48/F-55 | NE, dokud není potvrzen USB device/gadget mode | Hardware gate. Host USB port není důkaz device role. |
| USB storage / config mode | F-43, platform | Částečně | Lokální export/import profilů přes existující filesystem je software-only; USB mass-storage gadget vyžaduje device role. |
| Serial console | platform/USB | ČÁSTEČNĚ | Software serial console přes již dostupný UART/USB serial; ověřit konektor/role. |
| LED/status and switch-selected workflows | UI/recipes | ANO | Převzít jako UI mode selector, explicitní confirmation, progress/status, cancel. |
| BLE remote trigger/geofence | F-42 / BLE | ČÁSTEČNĚ | Neprioritní; Bluetooth existuje, ale bezpečné pairing/authentication a trigger policy vyžadují návrh. Ne remote attack trigger. |
| HID + Ethernet simultaneous | F-46/F-48 | NE bez USB device support | Neplánovat jako onboard, dokud role-switch/USB gadget neověřeno. |

**Software-only přínos:** payload/recipe framework, mode profiles, status/cancel, logging. Ne emulace různých USB zařízení.

## 4. Plunder Bug LAN Tap

Hak5 uvádí Plunder Bug jako USB-C Ethernet tap s ASIX AX88772C, auto-negotiation 10/100 Base-T a passive recording nebo active scanning. Je to fyzický tap/USB NIC, nikoli jen PCAP software. Zdroj: [Plunder Bug](https://hak5.org/products/bug).

- F-15 už umí PCAP capture; F-16 je inline capture/bridge.
- Flipper One má RJ45 PHY porty, ale vlastní porty neposkytují automaticky third-party USB tap kopii provozu.
- Bez dalšího hardware lze převzít **capture workflow, filter presets, ring-buffer, live stats, export, packet metadata**.
- Nelze převzít nezávislý pasivní tap na jiném Ethernet kabelu, pokud Flipper není fyzicky inline a jeho dva porty jsou již použity pro bridge.
- F-56 zůstává hardware study; nepřidávat jako onboard funkci.

## 5. WiFi Pineapple Pager

Pager je standalone handheld s displejem, ovládáním, alerty, haptics, battery, dual-radio tri-band Wi-Fi 2.4/5/6 GHz, BLE, Ethernet adapter, payloads, PineAP, dashboard a live Wi-Fi event alerts. Hak5 uvádí dual radio array a standalone workflow. Zdroje: [Pager product](https://hak5.org/products/pager), [shop specs](https://shop.hak5.org/products/pager).

| Funkce | Stávající F | Bez dalšího HW? | Doporučení |
|---|---|---|---|
| Live Wi-Fi alerts | F-22/F-23/F-26/F-49/F-50 | ANO, v rozsahu jednoho rádia | Převzít event alert queue: nový AP, security downgrade, deauth burst, unknown BSSID, signal threshold. |
| On-device dashboard | F-41/F-39 | ANO | UI workflow: summary → details → acknowledge → save report. |
| Dual-radio simultaneous survey | F-29 | NE, projekt uvádí jedno rádio | Bez druhého rádia nelze paralelně monitorovat a připojit se na jiný channel/SSID bez kompromisu. |
| 6 GHz / tri-band | F-27/F-28 | Hardware Wi-Fi 6E uveden, ale bands/driver behavior ověřit | Neclaim full Pager parity; monitor mode/6 GHz channel support test. |
| DuckyScript/Bash payload engine | F-02/F-51 | Recipe engine software-only, USB HID role ne | Převzít declarative diagnostic recipes, ne attack payload ecosystem. |
| Battery/haptic alerts | UI/platform | Hardware-specific | Využít existující display/LED/audio pouze pokud je dostupné; žádné nové hardware assumption. |

**Doporučení:** F-49/F-50/F-51 doplnit o Pager-like **Alert & Triage screen** – priorita, timestamp, AP/BSSID, channel, evidence, acknowledge, baseline compare, report. To je možné bez dalšího HW.

## 6. O.MG Malicious Cable Detector

O.MG MCD je samostatný hardware. Zdroje Hak5 potvrzují, že produkt existuje; dostupný produktový popis uvádí testování kabelu před připojením a blokování datových linek. Technický popis třetí strany uvádí 200 kHz elektrické/aktivitní sampling; tento údaj je třeba před případnou implementací ověřit v oficiálním O.MG dokumentu. Zdroje: [Hak5 product catalog](https://shop.hak5.org/products), [O.MG MCD product description](https://lab401.com/collections/hak5/products/o-mg-malicious-cable-detector).

### Důležitá korekce

MCD **není pouze USB descriptor scanner**. Jeho hlavní princip je hardware-level měření elektrické/aktivitní charakteristiky kabelu a možnost datového blockeru. Descriptor inventory je jen doplňková softwarová kontrola enumerovaného USB zařízení.

### Co Flipper One zvládne bez dalšího HW

- enumerovat připojené USB zařízení, pokud jeho host stack poskytuje descriptors,
- zobrazit VID/PID, manufacturer/product/serial string, interface class, endpointy a případné composite interface,
- označit neznámé nebo změněné zařízení oproti lokální baseline,
- zaznamenat událost připojení/odpojení,
- upozornit na nečekanou HID + network/storage kombinaci (heuristika, ne verdict).

### Co nezvládne software-only

- měřit analogový odběr/aktivitu kabelu v MCD režimu,
- detekovat skrytý implantát, který se hostu neenumeruje,
- zaručit, že kabel je bezpečný,
- fyzicky odpojit D+/D− a fungovat jako USB data blocker, pokud není v cestě hardwarový switch.

Navrhovaný název softwarové funkce: **USB Device Inventory & Baseline Triage**, nikoli „Malicious Cable Detector“. Výsledek musí být „known/unknown/suspicious descriptor pattern“, nikdy „clean cable“.

## 7. Souhrnná tabulka – no-extra-HW

| Zařízení / funkce | Překryv v F-01 až F-57 | Co převzít bez HW | Nový engine? |
|---|---|---|---|
| Packet Squirrel PCAP | F-15/F-16 | Capture recipes, filter presets, status, metadata | NE |
| Packet Squirrel bridge/gate | F-16/F-44 | explicit bridge state, safe gate, counters, fail-safe | Možná rozšíření F-16 |
| Packet Squirrel VPN | F-41/F-42 | local management VPN profile, pokud OS balíky podporují | NE |
| Packet Squirrel DNS/proxy manipulation | F-15/F-16 | pouze controlled lab option, ne MVP | NE / odložit |
| Shark Jack recon | F-10/F-11/F-34 | recipe + live output | NE |
| SharkLink | F-01/F-05/F-08/F-13 | dual-port VLAN/ACL reachability test | **ANO – workflow rozšíření** |
| Bash Bunny USB personality | F-46/F-48/F-55 | mode/recipe framework pouze | NE; device mode HW gate |
| Plunder Bug | F-15/F-16/F-56 | PCAP workflow | NE; fyzický tap vyžaduje HW |
| Pineapple Pager alerts/UI | F-22/F-23/F-26/F-39/F-41/F-49/F-50/F-51 | alert queue, triage screen, live result | NE |
| MCD | F-47/F-48 | USB inventory/descriptor baseline | **ANO – software triage**, ne MCD |
| MCD analog sensing/data blocker | žádné | nic bez HW | NE |

## 8. Doporučené změny do F-plánu

1. **F-15:** doplnit capture recipe layer (presets, ring buffer, snaplen/size limit, auto-stop, live stats, report).
2. **F-16:** přepsat „neviditelný bridge“ na explicitní inline L2 bridge/forwarding test; přidat visible Gatekeeper, counters, fail-safe. Transparentní ≠ neodhalitelný.
3. **F-02/F-13:** doplnit Dual-Port Connectivity & Segmentation Test inspirovaný SharkLink; není to totéž co F-18 throughput reflector.
4. **F-39/F-41/F-49/F-50:** přidat Alert & Triage screen / live result event queue inspirovanou Pagerem.
5. **F-47/F-48:** přidat USB Device Inventory & Baseline Triage; jasně oddělit od MCD hardware-level detekce.
6. **F-56:** ponechat jako externí HW study; žádná onboard emulace Plunder Bug.
7. **F-46/F-55:** zůstat pod USB device-role gate; bez potvrzené device role žádné HID/USB multi-personality tvrzení.

## 8.1 Převod doporučení do F-plánu (2026-11-30)

Rozhodnutí vlastníka: doporučení níže jsou převzata do `AGENTS.md` jako backlog. Nejde o implementaci ani potvrzení HW schopností.

- F-15: capture recipe layer nad existujícím PCAP enginem.
- F-16: explicitní L2 bridge, counters, visible gate a fail-safe; bez tvrzení o neviditelnosti.
- F-02/F-13: Dual-Port Connectivity & Segmentation Test; end-to-end ACL/firewall vyžaduje nezávislý peer.
- F-39/F-41/F-49/F-50: Pager-like Alert & Triage fronta a report.
- F-47/F-48: USB Device Inventory & Baseline Triage; jen enumerovaná zařízení a dostupné descriptors, nikoli MCD.
- F-56: převzata kompletní Plunder Bug HW studie včetně ASIX AX88772C, 10/100 Base-T, pasivního záznamu/aktivního skenu, limitu dvou RJ45, rozdílu mezi inline capture a nezávislým tapem, software-only workflow a externího HW gate.
- F-46/F-55: USB device/gadget role zůstává HW gate.
- F-58: DNS sinkhole/spoof je evidován jako oddělený laboratorní scénář. Pouze izolovaná autorizovaná laboratoř, explicitní scope/consent, omezení klientů/domén, časový limit, audit log a okamžitý rollback. Nikdy produkční default ani běžný AutoTest; žádné skryté přesměrování nebo sběr credentialů.

## 9. Hardware verification gate

Před tvrzením „bez dalšího HW“ ověřit na skutečné Flipper One revizi:
- oba RJ45 současně: link, IP, bridge, forwarding, capture na obou portech,
- fail-safe bridge/gate rollback po crash/reboot,
- USB host API a dostupné descriptors,
- USB port role/device gadget support (pro Bash Bunny/Rubber Ducky),
- Wi-Fi radio: monitor mode, 6 GHz channels, channel hopping, STA+monitor concurrency,
- dostupnost LED/audio/haptics pro alert feedback.

Všechny výsledky zapisovat do `docs/verification.md` podle pravidel `AGENTS.md`: [ověřeno: zdroj+datum], [neověřeno], [předpoklad].

## Zdroje

- Packet Squirrel Mark II: https://hak5.org/products/packet-squirrel-mark-ii
- Packet Squirrel payload repository: https://github.com/hak5/packetsquirrel-payloads
- Shark Jack: https://shop.hak5.org/products/shark-jack
- Shark Jack Display / SharkLink: https://hak5.org/products/shark-jack-display
- Bash Bunny: https://shop.hak5.org/products/bash-bunny
- Bash Bunny features: https://shop.hak5.org/pages/bash-bunny-features
- Plunder Bug: https://hak5.org/products/bug
- WiFi Pineapple Pager: https://hak5.org/products/pager
- Pager specs: https://shop.hak5.org/products/pager
- Hak5 product catalog / MCD listing: https://shop.hak5.org/products
- O.MG Malicious Cable Detector overview: https://lab401.com/collections/hak5/products/o-mg-malicious-cable-detector

