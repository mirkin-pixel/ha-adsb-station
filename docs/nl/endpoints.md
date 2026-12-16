# Over de endpoints

Alle endpoints zijn gewone HTTP-adressen zonder authenticatie op je lokale netwerk:

- `http://<host>:8080/<pad>/aircraft.json`, de vliegtuiglijst van je decoder.
- `<pad>/stats.json` en `<pad>/receiver.json`, die automatisch naast `aircraft.json` gevonden worden.
- `http://<host>:8754/monitor.json`, de statuspagina van `fr24feed`.
- `http://<host>:8080/status.json`, de statuspagina van PiAware.
- `http://<host>:30053/ajax/stats`, de statistieken van `pfclient`.

Die laatste drie worden alleen gelezen door de entry die voor die feeder is ingericht.

Verder wordt er niets benaderd tenzij je erom vraagt. Er zijn twee uitzonderingen, elk met een eigen instelling. [Een route opzoeken](routes.md) spreekt via HTTPS `adsb.im` aan en geeft niets mee behalve een callsign en de positie waar hij gehoord is. [Een foto opzoeken](photos.md) spreekt via HTTPS `api.planespotters.net` aan en geeft niets mee behalve het adres dat het vliegtuig uitzendt en, als je decoder die kent, de registratie; de foto zelf laadt je browser of telefoon pas als hij hem toont. Laat je ze allebei uit, dan verlaat de integratie je netwerk nooit.

De integratie leest ze alleen uit en schrijft nooit. Afstanden worden gemeten vanaf de antennepositie in `receiver.json`; publiceert de decoder die niet, dan wordt de thuislocatie van je Home Assistant-installatie gebruikt, dus zorg dat die locatie klopt. **Configureren** zegt bovenaan welke van de twee in gebruik is.

Veldnamen verschillen per decoder. De fr24feed-fork meldt `altitude` en `speed` waar dump1090-fa en readsb `alt_baro` en `gs` melden; de integratie begrijpt beide. Het aantal berichten per seconde komt uit twee opeenvolgende metingen van de statistieken, standaard een minuut uit elkaar; na een herstart van de ontvanger wordt de eerste waarde overgeslagen omdat de teller dan opnieuw begint.
