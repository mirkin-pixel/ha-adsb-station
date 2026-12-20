# ADS-B Station voor Home Assistant

**Zie wat je eigen antenne hoort, in Home Assistant. Geen cloud, geen account, geen API-sleutel.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../images/card-map-dark-nl.png">
  <img src="../images/card-map-light-nl.png" alt="De stationskaart op een landkaart: vliegtuigen rond een station tussen Schiphol en Utrecht, elk in de kleur van zijn hoogte met het spoor van de laatste vijf minuten, een KLM Boeing 737-800 overhead op weg naar Schiphol, een aangetikte Transavia met zijn route en waar hij het dichtst langskomt, de vliegtuigen dichtbij en de cijfers van het station als badges bovenaan" width="640">
</picture>

**Probeer hem eerst:** [de kaart in je browser](https://mirkin-pixel.github.io/ha-adsb-station/playground/), met een verzonnen lucht. Je hoeft niets te installeren.

ADS-B Station leest de ADS-B-ontvanger uit die je zelf draait, op je eigen netwerk, en blijft werken als het internet eruit ligt. Het maakt niet uit aan welk netwerk je voedt, of aan geen enkel.

## Wat je krijgt

- **Sensoren voor je station**: ontvangen vliegtuigen, berichten per seconde, signaal en ruis, het dichtstbijzijnde, hoogste en snelste vliegtuig, bereikrecords in acht richtingen, en de feedstatus van elk netwerk.
- **Een dashboardkaart** met een radar of een landkaart, sporen, routes en foto's, de vliegtuigen dichtbij en een bord van wat er overkwam.
- **Events om op te automatiseren**: een vliegtuig dat zo overkomt, een van je watchlist, een in nood, een nieuw record.
- **Hardop vragen**: tien voor Assist, en dezelfde als hulpmiddel voor een AI-assistent.
- **Standaard lokaal**: routes en foto's zijn het enige dat van internet komt, en alleen als je ze aanzet.

## Aan de slag

Je hebt Home Assistant 2025.7 of nieuwer nodig, en een decoder die een `aircraft.json` op je netwerk aanbiedt: readsb, dump1090-fa, of die in fr24feed.

1. **Installeren.** Open de repository in de Marktplaats (HACS vóór Home Assistant 2026.11) en klik op **Download**, en herstart als Home Assistant erom vraagt.

   [![Open je Home Assistant en open een repository in de Marktplaats.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mirkin-pixel&repository=ha-adsb-station)

2. **Je station toevoegen.** Kies onder **Instellingen → Apparaten & diensten → Integratie toevoegen** voor **ADS-B Station** en typ het adres van je ontvanger. De decoder en de feeders worden voor je gevonden: één klik voegt de eerste toe, en de andere wachten onder **Ontdekt** op een klik per stuk; zie [Configuratie](configuration.md).
3. **De kaart op een dashboard zetten.** Bewerk een dashboard, voeg een kaart toe en kies **ADS-B Station**; zie [Dashboards](dashboards.md).

## Documentatie

| | |
|---|---|
| [Entiteiten](entities.md) | Elke entiteit, wat hij betekent en waar hij vandaan komt |
| [Feeders](feeders.md) | Wat elke feeder toevoegt, en waar je antenne geblokkeerd zit |
| [Welke decoder](decoders.md) | Wat elke decoder kan vertellen, de vliegtuigdatabase, en de namen die meegeleverd worden |
| [Configuratie](configuration.md) | Een station opzetten, de opties, en wat overhead precies betekent |
| [Waar een vlucht heen gaat](routes.md) | Een gegeven dat niet van je eigen netwerk kan komen |
| [Hoe hij eruitziet](photos.md) | Een foto van elk vliegtuig, met de naam van de fotograaf erbij |
| [Als er iets overkomt](passages.md) | Passages, het bord, en een toestel zien aankomen voordat het er is |
| [Een lijst om in de gaten te houden](watchlist.md) | Toestellen die je wilt weten zodra ze opduiken |
| [Iets vragen](services.md) | De acties die antwoorden, met antwoordgegevens |
| [Hardop vragen](voice.md) | Tien vragen voor Assist, en hulpmiddelen voor AI-assistenten, beantwoord vanaf je eigen dak |
| [Dashboards](dashboards.md) | De kaart die met de integratie meekomt, en andere om te bouwen |
| [Voorbeeldautomatiseringen](automations.md) | Meldingen, aankondigingen en waarop je triggert |
| [Over de endpoints](endpoints.md) | Wat er gelezen wordt, hoe vaak, en wat het kost |
| [Problemen oplossen](troubleshooting.md) | Als er iets niet is, wat hij niet kan, en verwijderen |

## Vertalen

Spreekt de integratie jouw taal nog niet? Je kunt helpen: de namen van de entiteiten, de configuratie, de dashboardkaarten en de antwoorden die hij hardop geeft zijn allemaal te vertalen, en de kaart hieronder laat zien hoe ver elke taal is.

Vertalen doe je op [Weblate](https://hosted.weblate.org/engage/ads-b-station/), gewoon in je browser, en je hoeft er niet voor te kunnen programmeren. Je logt in met een e-mailadres, of met een account dat je al hebt, zoals GitHub, GitLab of Google. Een halve vertaling helpt ook: wat ontbreekt blijft Engels tot iemand het invult. De vragen die Assist begrijpt komen via een pull request; het issue [New language](https://github.com/mirkin-pixel/ha-adsb-station/issues/new?template=new_language.yml) legt uit wat daarbij komt kijken.

[![Vertaalstatus per taal](https://hosted.weblate.org/widget/ads-b-station/open-graph.png)](https://hosted.weblate.org/engage/ads-b-station/)

## Bijwerken

Vanaf 1.0 breekt een update binnen dezelfde hoofdversie niets van wat je erop gebouwd hebt: entiteits-ID's en hun geschiedenis, attributen, acties en hun antwoorden, en events blijven zoals ze zijn. Wat er precies beloofd wordt, staat in [CONTRIBUTING.md](../../CONTRIBUTING.md#what-a-version-number-promises) (Engels). Een update vraagt om een herstart; ververs daarna de browser, zodat ook de kaarten de nieuwe zijn.

## Vragen en ideeën

Stel een vraag of deel een idee in [Discussions](https://github.com/mirkin-pixel/ha-adsb-station/discussions), onder Q&A of Ideas. Iets wat niet werkt hoort in een [issue](https://github.com/mirkin-pixel/ha-adsb-station/issues/new?template=bug_report.yml), met wat de [pagina over problemen oplossen](troubleshooting.md) vraagt.
