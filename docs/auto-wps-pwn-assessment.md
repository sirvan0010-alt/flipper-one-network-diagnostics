# AUTO-WPS-PWN – technické posouzení a bezpečné převzetí funkcí

Datum zařazení: 2026-12-01  
Stav: **ANALÝZA / backlog**, nikoli implementace. Původní tvrzení o nástroji AUTO-WPS-PWN a autorovi „netrunner01“ zatím není nezávisle ověřeno. Neuvádět jej jako potvrzený projekt ani jako ověřený zdroj.

## Záměr

Vyhodnotit popisovaný workflow (WPS discovery, kontrola konfigurace, následná inventarizace sítě a report) pro Flipper One. Cílem je rozšířit autorizovanou Wi-Fi diagnostiku a bezpečnostní audit, nikoli vytvořit automatický nástroj pro kompromitaci cizích sítí.

## Navrhovaná funkce F-59

**F-59 – WPS Security Assessment & Post-Association Network Inventory**

- Pasivně detekovat AP, která inzerují WPS, a evidovat BSSID, SSID (pokud je vysíláno), kanál, RSSI, bezpečnostní režim a dostupné WPS informační prvky.
- Vyhodnotit konfiguraci a známé rizikové indikátory WPS; výsledek označit jako indikaci vyžadující ověření, nikoli jako důkaz prolomitelnosti.
- Poskytnout ručně spouštěný, výslovně autorizovaný kontrolní workflow pro vlastní AP. Výchozí režim je pasivní.
- Po legitimním připojení k síti uživatelem nebo správcem provést inventarizaci povoleného rozsahu: ARP/ND discovery, Nmap service discovery a evidenci dostupných služeb. Rozsah, cíle a typ skenu musí být před spuštěním zobrazeny a potvrzeny.
- Výstup ukládat do SQLite a lokálního reportu; propojit s F-23, F-26, F-33 až F-38 a F-41.
- Každý nález opatřit časem, rozhraním, zdrojem důkazu, verzí nástroje a omezeními.

## Bezpečnostní hranice

- Nepřebírat automatizované hádání/prolamování WPS PIN, brute-force, Pixie-Dust exploitation ani automatické připojování k cizím sítím.
- Nepřidávat automatický ARP spoofing, DNS spoofing, MITM, phishing ani přesměrování klientů. Tyto scénáře zůstávají mimo běžný diagnostický workflow; případné laboratorní DNS sinkhole/spoof se řídí výhradně F-58.
- Žádné získávání, ukládání ani zobrazování cizích přihlašovacích údajů.
- Aktivní testy pouze na vlastním AP nebo v písemně/explicitně autorizovaném izolovaném labu; povinný scope, potvrzení, časový limit, audit log a okamžitý stop.
- Safe mode musí zůstat výchozí a blokovat aktivní asociaci, probing i skenování.

## Hardwarové a softwarové požadavky

- ARM64 Linux buildy nástrojů a jejich závislostí; ověřit dostupnost balíčků a kompatibilitu s cílovým OS.
- Wi-Fi chipset/driver musí podporovat požadované pasivní monitorování a radiotap; ověřit skutečné pásmo/kanál a regulační omezení na cílovém hardwaru.
- WPS detekce je datově nenáročná. Nmap a běžný inventář jsou CPU/I/O úloha; 8 GB RAM je pro tento workflow očekávaně dostatečných. Jde o předběžný odhad, nikoli měření na Flipper One.
- PCAP ukládat streamovaně do UFS nebo externího úložiště s limitem/ring bufferem; neakumulovat neomezené pakety v RAM.
- Pokud se používá externí Wi-Fi adaptér, ověřit USB ID, ovladač, firmware, monitor mode, souběh rozhraní a napájení.

## Akceptační testy

1. Pasivně rozpoznat WPS IE u vlastního laboratorního AP a uložit reprodukovatelný důkaz.
2. Správně rozlišit „WPS inzerováno“, „riziková konfigurace indikována“ a „zranitelnost potvrzena“; nepoužívat falešný binární verdikt.
3. Ověřit, že safe mode neprovádí asociaci, PIN pokusy, aktivní probing ani Nmap scan.
4. V autorizovaném rozsahu po ručním připojení vytvořit inventář zařízení a služeb a uložit report.
5. Ověřit RAM, CPU, teplotu, USB stabilitu a PCAP zápis při souběhu s dashboardem a dalšími plánovanými kolektory.
6. Ověřit ARM64 balíčky a závislosti na konkrétním image/OS; zaznamenat přesné verze.

## Stav a návaznosti

- **F-59: návrh/backlog; nic není implementováno ani hardwarově ověřeno.**
- Návaznost: F-20, F-22, F-23, F-26, F-27, F-34 až F-38, F-41, F-44 a F-58.
- Milníky: pasivní detekce M5/M6; autorizovaná inventarizace M6; hardwarové a výkonové ověření M2/M7 podle dostupnosti cílového zařízení.
