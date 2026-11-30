# Hak5-inspired concepts for Flipper One

Status: návrhová poznámka / gap analysis. Nejde o potvrzení implementace ani o změnu závazné matice F-01 až F-45.

Datum rešerše: 2026-11-30.

## Cíl

Z Hak5 přebírat užitečné principy pracovního postupu, automatizace a modularity, nikoli kopírovat proprietární rozhraní nebo zavádět skryté sběrové a útočné funkce. Prioritou je lokální, auditovatelná diagnostika s pasivním režimem jako výchozím stavem.

## 1. USB Rubber Ducky – HID a servisní automatizace

USB Rubber Ducky se vůči hostitelskému počítači prezentuje jako HID klávesnice a zadává klávesové sekvence podle skriptu. DuckyScript 3.0 má strukturované řízení toku, smyčky, funkce a rozšíření.

### Možné převzetí

- Volitelný modul pro autorizovanou servisní automatizaci.
- Spouštění bezpečných servisních scénářů, např. otevření systémových informací nebo spuštění uživatelem schváleného diagnostického skriptu.
- Auditní záznam: zvolený scénář, čas, cílový profil a výsledek.

### Omezení a ověření

V AGENTS.md jsou USB porty Flipper One uvedeny jako host porty. To neprokazuje, že některý port podporuje USB device/gadget režim pro HID emulaci. Před implementací ověřit řadič, fyzické zapojení, režim USB, kernel/driver a podporu firmware. Pokud device mode není dostupný, zvážit samostatný USB gadget modul. Neimplementovat skryté spouštění payloadů ani automatické získávání oprávnění.

Stav hardwaru: **[neověřeno – nutné testovat na cílové platformě]**.

## 2. Key Croc – událostmi řízená automatizace, nikoli keylogging

Key Croc je inline USB zařízení pro záznam klávesových vstupů a reakce na rozpoznané vzory. Záznam kláves může zachytit hesla, tokeny, soukromé zprávy a obsah terminálu.

### Rozhodnutí pro Flipper One

Nepřebírat keylogging, ukládání okolních stisků ani exfiltraci vstupu. Převzít pouze obecný princip událost → pravidlo → diagnostická akce.

Navrhovaný bezpečný model Input Event Automation:
- USB Ethernet adaptér připojen → detekovat interface.
- Link up/down nebo změna rychlosti → zaznamenat událost.
- Diagnostický profil dokončen → uložit výsledek do SQLite.
- Nové zařízení oproti baseline → označit pro kontrolu.

Ukládat jen diagnostická metadata a události, ne obsah klávesnice.

## 3. O.MG Cable – inspirace pro otevřené USB moduly

O.MG Cable demonstruje, že kabel může obsahovat aktivní elektroniku, HID funkcionalitu a vzdálené řízení. Jeho skryté implantátové vlastnosti nejsou vhodné pro síťový diagnostický projekt.

### Možné převzetí

Navrhnout otevřenou, viditelně označenou a dokumentovanou modulární USB architekturu:
- Ethernet diagnostický modul.
- Wi-Fi monitor modul.
- UART servisní adaptér.
- Volitelný HID servisní modul, pouze pokud bude podporován hardwarem.

Každý modul by měl mít identifikaci, deklarované schopnosti, oprávnění a audit spouštěných funkcí.

Nepřebírat skrytý vzdálený přístup, stealth režim, automatické payloady ani skrytý sběr dat.

## 4. WiFi Pineapple – bezpečný Wi-Fi průzkum a audit

WiFi Pineapple kombinuje pasivní průzkum, přehled AP/klientů, rogue AP scénáře, aktivní manipulaci s management rámci, WPA/WPA Enterprise testy a automatizované kampaně.

### 4.1 Rogue AP detekce

Implementovat pasivní detekci a porovnání s baseline:
- stejný SSID s novou BSSID,
- změna bezpečnostních parametrů,
- nečekané AP nebo změny kanálu,
- podobně pojmenovaná síť,
- změna známého AP.

Stejné SSID a odlišná BSSID samo o sobě není důkaz rogue AP (běžné multi-AP/mesh sítě). Výsledek musí být klasifikován jako podezření a vyhodnocen z více znaků.

### 4.2 Deauthentication a odolnost klientů

Deauthentication rámce mohou odpojovat klienty a způsobovat výpadky. Nezařazovat do běžného AutoTestu automatické odpojování klientů ani opakované vysílání deauth rámců.

Bezpečná alternativa: Wi-Fi Resilience Audit, který pasivně zjišťuje PMF/802.11w konfiguraci, sleduje roaming a změny spojení a vytváří report. Aktivní rušivé testy nejsou součástí základního produktu.

### 4.3 WPA handshake a přihlašovací údaje

Záznam handshake může být použit pro autorizovaný offline audit, ale také pro neoprávněné pokusy o získání hesla. Automatické zachytávání handshake a crackování nezařazovat do základního AutoTestu.

Bezpečná alternativa:
- kontrola WPA2/WPA3 a zastaralých protokolů,
- kontrola PMF,
- identifikace otevřených sítí,
- kontrola konfigurace Enterprise EAP,
- kontrola ověřování serverového certifikátu,
- report bez ukládání hesel či autentizačních tajemství.

## Návrhové funkce pro případné doplnění backlogu

Tyto položky jsou návrhy; nepřidávají se automaticky do závazné matice F-01 až F-45, dokud nejsou odsouhlaseny:

- **Diagnostic Recipes:** skládání existujících kolektorů do opakovatelných scénářů.
- **Live Results:** průběžné zobrazování výsledků během diagnostiky.
- **Scope Profiles:** uložené rozsahy, cíle a seznamy autorizovaných zařízení.
- **Capture Sessions:** jednotné řízení PCAP, metadata, historie a export.
- **Local Campaigns:** lokální automatizované kampaně s reportem.
- **Input Event Automation:** bezpečné reakce na diagnostické události, bez zachytávání kláves.

## Bezpečnostní a implementační zásady

1. Pasivní režim je výchozí.
2. Aktivní funkce vyžaduje explicitní povolení, vymezený rozsah a přehled generovaného provozu.
3. Žádné skryté keylogging, exfiltrace přihlašovacích údajů nebo vzdálené implantáty.
4. Každý kolektor vrací verzovaný JSON výsledek a zaznamenává nástroj, verzi, čas, rozhraní a omezení.
5. Všechny výsledky zůstávají lokální; cloud není povinný.
6. Hardware a USB role se označují jako neověřené, dokud neexistuje reprodukovatelný test na cílové platformě.

## Primární zdroje

- Hak5 USB Rubber Ducky: https://shop.hak5.org/products/usb-rubber-ducky/
- Oficiální DuckyScript payload repository: https://github.com/hak5/usbrubberducky-payloads
- Hak5 Key Croc: https://www.hakshop.com/products/key-croc
- Hak5 O.MG Cable: https://hak5.org/products/omg-cable-woven
- Hak5 WiFi Pineapple features: https://hak5.org/pages/wifi-pineapple-features
- Hak5 WiFi Pineapple product: https://shop.hak5.org/products/wifi-pineapple

## Další krok

Před přidáním jakékoli HID nebo Wi-Fi aktivní funkce doplnit hardwarová ověření do docs/verification.md. Funkční návrhy následně projít a případně rozšířit backlog, nikoli je považovat za implementované.


## Aktualizace 2026-11-30 – zařazení do F-plánu A

Na základě výslovného rozhodnutí vlastníka byly bezpečné návrhy a hardwarové gate rozpracovány do F-plánu A jako nové položky F-46 až F-57. Původní F-01 až F-45 zůstávají beze změny. Podrobný rozsah, srovnání ESP32-Deauther vs. Hak5 WiFi Pineapple a další kandidátní zařízení jsou v [docs/f-plan-a-hak5-expansion.md](f-plan-a-hak5-expansion.md). Položky jsou backlog/návrh, nikoli implementované funkce.
