# EU software tender shortlist from TED (CPV 722*)

A worked example for the [eu-ted-tender-monitor](../skills/eu-ted-tender-monitor/SKILL.md) skill.
It takes one week of EU contract notices for software and IT services, removes notices that only
mention a software CPV alongside unrelated work, drops deadlines that have already passed, and sorts
the rest by submission deadline. The result is a shortlist a bid team can review in a few minutes.

**Snapshot:** 2026-12-28T03:50:48+00:00 (UTC). Window: contract notices published from 2026-12-21 to 2026-12-28.

## Why this is not an Actor run

The notices were read directly from the official, keyless [TED Search API v3](https://docs.ted.europa.eu/api/index.html)
with the Python standard library. No Apify token and no paid Actor run were used. The
[EU TED Tender Search & Change Monitor](https://apify.com/hakuitachi/eu-ted-tender-change-monitor) Actor
runs the same kind of search through an agent and can also track deadline, value, corrigendum and award
changes between runs. Actor runs are pay-per-event.

## Query

```text
POST https://api.ted.europa.eu/v3/notices/search
classification-cpv=722* AND notice-type=cn-standard AND publication-date>=20261221
```

The API returned HTTP 200 and 449 matching notices. All 449 were downloaded over several pages, and publication numbers were unique.

## Cleaning

| Step | Notices left |
| --- | --- |
| Contract notices matching CPV 722* in the window | 449 |
| Keep notices whose CPV codes are all IT or software (divisions 72 and 48) | 319 |
| Drop notices whose submission deadline is before 2026-12-28 | 316 |
| Of those, notices with a submission deadline listed | 243 |
| Of those, notices with no submission deadline listed | 73 |

130 notices matched 722* but also carried non-IT CPV codes, for example property analysis or
construction lots. A CPV prefix match alone is therefore not a software shortlist.

Deadlines are the earliest lot deadline on or after the snapshot date. Values are the estimated
procedure value as published; many notices do not disclose one. Titles are the English TED titles,
which keep the original-language title after the CPV description. Buyer names are contracting
authorities. No contact persons, emails or phone numbers are included.

## Shortlist: earliest open deadlines

| Deadline | TED notice | Country | Buyer | Title (English TED title) | CPV 722 codes | Estimated value |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-28 | [887945-2026](https://ted.europa.eu/en/notice/-/detail/887945-2026) | ROU | Spitalul Clinic Municipal de Urgenta Moinesti | Romania – Software maintenance and repair services – Servicii de întreținere și reparații de software pentru sistemului informatic Integrat H3 Concept și Servicii de asistență tehnică informatică pentru echipamente de colectare și procesare de date medicale FMD Mobile Asistent - Zebra TC25 | 72267000 | 2,329,440 RON |
| 2026-12-30 | [889976-2026](https://ted.europa.eu/en/notice/-/detail/889976-2026) | POL | Centrum Informatyki Resortu Finansów | Poland – System and support services – Świadczenie usługi III linii wsparcia i rozwoju Systemu SOFTLAB ERP | 72230000, 72250000, 72260000 | not disclosed |
| 2026-12-30 | [890039-2026](https://ted.europa.eu/en/notice/-/detail/890039-2026) | POL | POWIATOWE CENTRUM MEDYCZNE W GRÓJCU SPÓŁKA Z OGRANICZONĄ ODPOWIEDZIALNOŚCIĄ | Poland – Software maintenance and repair services – Świadczenie usług serwisowych dla systemów informatycznych HIS (Eskulap) i ERP (Impuls EVO) na potrzeby Powiatowego Centrum Medycznego w Grójcu Sp. z o.o. | 72267000 | not disclosed |
| 2026-12-30 | [893380-2026](https://ted.europa.eu/en/notice/-/detail/893380-2026) | POL | Wojewódzki Szpital Zespolony im. dr. Romana Ostrzyckiego w Koninie | Poland – Software-related services – Świadczenie usług opieki serwisowej oraz dostępu do nowych wersji programów komputerowych umożliwiających bieżącą eksploatację szpitalnych systemów informatycznych wraz z monitoringiem infrastruktury i usługą SOC na potrzeby Wojewódzkiego Szpitala Zespolonego im. dr. Romana Ostrzyckiego w Koninie | 72260000, 72267000 | not disclosed |
| 2026-12-30 | [894359-2026](https://ted.europa.eu/en/notice/-/detail/894359-2026) | POL | Województwo Śląskie | Poland – System and support services – Usługa asysty technicznej serwisów internetowych Urzędu Marszałkowskiego Województwa Śląskiego wraz z ich rozbudową i modyfikacją (w tym CMS) oraz utworzeniem nowych serwisów internetowych. | 72250000 | not disclosed |
| 2026-12-30 | [901952-2026](https://ted.europa.eu/en/notice/-/detail/901952-2026) | POL | SAMODZIELNY PUBLICZNY ZAKŁAD OPIEKI ZDROWOTNEJ | Poland – IT services: consulting, software development, Internet and support – Dostęp do nowych wersji oraz świadcznie opieki serwisowej dla zintegrowanego systemu informatycznego | 72250000, 72260000, 72267000, 72268000 | not disclosed |
| 2026-12-31 | [891419-2026](https://ted.europa.eu/en/notice/-/detail/891419-2026) | POL | Narodowy Fundusz Zdrowia Centrala | Poland – Software-related services – Zakup usług subskrypcji oraz serwisu pogwarancyjnego dla urządzeń Palo Alto | 72220000, 72260000 | 2,271,300 PLN |
| 2026-12-31 | [895192-2026](https://ted.europa.eu/en/notice/-/detail/895192-2026) | LTU | UAB Ignitis grupės paslaugų centras (PV) | Lithuania – Software-related services – (2026-GSC-450) Viešosios debesijos paslaugos | 72260000 | 25,000,000 EUR |
| 2027-01-01 | [889812-2026](https://ted.europa.eu/en/notice/-/detail/889812-2026) | ESP | Departamento de Desarrollo Rural y Medio Ambiente, Gobierno de Navarra | Spain – Programming services of application software – LOT-001 | 72212000 | 262,710 EUR |
| 2027-01-04 | [889909-2026](https://ted.europa.eu/en/notice/-/detail/889909-2026) | POL | Centrum e-Zdrowia | Poland – Software package and information systems – Udzielenie Zamawiającemu licencji do Systemu wspierającego analizę interakcji lekowych i bezpieczeństwa farmakoterapii | 72268000 | 27,730,000 PLN |
| 2027-01-04 | [893030-2026](https://ted.europa.eu/en/notice/-/detail/893030-2026) | FRA | KEDGE BUSINESS SCHOOL | France – Miscellaneous software development services and computer systems – Acquisition d'un outil en ligne pour la réalisation d'activités interactives, participatives et collaboratives en synchrone et asynchrone | 72212900 | 115,000 EUR |
| 2027-01-04 | [902696-2026](https://ted.europa.eu/en/notice/-/detail/902696-2026) | POL | Gdański Uniwersytet Medyczny | Poland – IT services: consulting, software development, Internet and support – Świadczenie usług opieki autorskiej, eksploatacyjnej oraz prac rozwojowych na rzecz Gdańskiego Uniwersytetu Medycznego w zakresie posiadanego oprogramowania Teta ME oraz Teta EDU | 72250000 | not disclosed |

The full cleaned set is produced by the script below. Deadlines on the snapshot day itself are kept,
so check the time of day on the official notice before relying on them.

## Reproduce

```bash
python3 examples/eu-software-tender-shortlist/ted_shortlist.py
```

The script uses the last 7 days from the day it runs, so a later run returns a different set.

## Run the same search through an agent

Connect the Apify MCP Server as described in the [root README](../README.md#mcp-configuration), then ask:

```text
Use the eu-ted-tender-monitor skill to list EU contract notices with CPV 722* published in the last 7 days.
Keep notices whose deadline is still open, sort by submission deadline, and return publication number,
buyer, buyer country, deadline, estimated value and the TED link.
```

## Daily digest without running a search

If a bid team would rather receive this shortlist by email, [EuroBid Radar](https://eurobid-radar.vercel.app/?utm_source=github&utm_campaign=gov-finance-agent-skills-eu-shortlist)
sends a workday digest of EU software and IT tenders (CPV 722*) at 07:30 CET, with relevance scores,
disclosed budgets, deadlines and links to the official notices. It offers a 7-day free trial with no
credit card required. Paid plans are listed on that page. EuroBid Radar is published by Draft & Ledger,
the same publisher as this repository's maintainer. It is not affiliated with the EU.

A step-by-step guide to the same data: [EU TED software and IT tender alerts (CPV 722)](https://eurobid-radar.vercel.app/guides/eu-ted-cpv-722-software-tender-alerts/).
