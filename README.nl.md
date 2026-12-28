<div align="center">

![Emthera](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/brand/logo_plate.png)

</div>

<div align="center">

[English](https://github.com/dielessen/emthera-ha) · [Nederlands](https://github.com/dielessen/emthera-ha/blob/main/README.nl.md)

</div>

# Emthera voor Home Assistant

Emthera is een thermostaat voor je centrale verwarming. De Hub, een klein kastje naast je ketel, verwarmt elke ruimte
volgens een eigen weekprogramma. De Hub leert voor elke ruimte hoe vroeg hij moet beginnen met opwarmen.

Deze integratie brengt de Hub in Home Assistant. Je krijgt een thermostaat per ruimte, een weekplannerkaart, de waarden
van je ketel en een dashboard.

**Status.** De Emthera Hub is in ontwikkeling en nog niet te koop. Zie [emthera.nl](https://emthera.nl). Deze
integratie hoort bij de Emthera Hub.

De handleiding van de Hub staat op [emthera.nl/handleiding](https://emthera.nl/handleiding). De oude BBQKees Gateway
E32 V2 is geen Hub en krijgt niets nieuws van Emthera.

De verwarming draait bij jou thuis en je hebt geen cloudaccount nodig.

## Wat je nodig hebt

- Een Hub, aangesloten op je ketel. De software van de Hub staat niet op GitHub. Op
  [emthera.nl/firmware](https://emthera.nl/firmware) staat waar je die vandaan haalt.
- Een ketel: zie "Wat is gecontroleerd" hieronder en de [ketelpagina](https://github.com/dielessen/emthera-ha/blob/main/docs/BOILERS.md) (Engels).
- Een temperatuur voor elke ruimte: een Bluetooth-thermometer, of een sensor of thermostaat die al in Home Assistant staat.
- **Home Assistant 2026.10.0 of nieuwer**, met een MQTT-broker en de MQTT-integratie. Als broker kun je de app Mosquitto broker
  gebruiken. Toevoegen in de Marketplace vraagt een GitHub-account.
- Een 2,4 GHz wifi-netwerk of een netwerkkabel.

## Wat het doet

**Je ruimtes**

- Een thermostaat per ruimte met Comfort, Eco, Nacht en Boost.
- Een weekprogramma per ruimte in een plannerkaart: sleep een tijd, kopieer een dag.
- Afwezig- en vakantiestand: als iedereen weg is, gaan de ruimtes koeler. Een zomerstand houdt de verwarming uit en laat
  warm water aan. Regelt de Hub je ketel, dan vraagt een ruimte onder 8 °C nog wel om warmte.
- Een ruimte kan op een vaste tijd terug naar een ingestelde temperatuur. Een ruimte kan ook alleen meeverwarmen: die vraagt boven 8 °C zelf nooit om warmte.
- Raam- en deurcontacten pauzeren een ruimte zolang een raam openstaat.
- Radiatorkranen per ruimte: elke kraan die Home Assistant kent, en Zigbee2MQTT-kranen die de Hub zelf aanstuurt.
- Optioneel Shelly-apparaten voor een vloerpomp en kranen van de vloerverwarming.

**Leren**

- De Hub leert per ruimte hoe snel die opwarmt en afkoelt. Daarmee bepaalt hij wanneer hij begint met stoken. "Wat
  de thermostaat heeft geleerd" zegt in gewone woorden wat hij heeft aangepast.

**Je ketel**

- Watertemperaturen, druk, brandersstarts en warmwaterverbruik, en de displaycode van de ketel in woorden. Een
  probleem verschijnt onder Reparaties.
- Gasverbruik voor verwarming en warm water, als je een gasmeter in Home Assistant hebt.

**In Home Assistant**

- Een kant-en-klaar dashboard, berichten op de telefoons die je kiest en de batterijstand van je sensoren en kranen.
- Een dagelijkse back-up van alle instellingen van de Hub, die je op een vervangende Hub kunt terugzetten.
- Updates van de software van de Hub vanuit Home Assistant, in Instellingen → Updates.
- De Hub blijft op zijn eigen programma verwarmen als Home Assistant offline is.
- Engels en Nederlands.

## Wat is gecontroleerd, en wat niet

- **EMS-ketels** zijn van de Bosch-groep (Bosch, Junkers, Buderus, Nefit). De Hub regelt zo'n ketel na jouw eigen
  bevestiging. Daarna kun je een begeleide ketel-test doen.
- **EMS+-ketels** worden gelezen, niet geregeld, totdat hun model is gecontroleerd. Nu is dat nog bij geen enkel model
  het geval.
- **OpenTherm-ketels** kunnen worden gelezen, want ze beschrijven zichzelf. De Hub is gebouwd om OpenTherm-ketels te regelen. Dat is nog niet op een echte ketel getest.
- De [ketelpagina](https://github.com/dielessen/emthera-ha/blob/main/docs/BOILERS.md) (Engels) noemt de families. Per familie staat er wat bekend is. Dat kan zijn dat
  de maker zegt dat hij de aansluiting heeft. Het kan ook een uitlezing door een Hub zijn, of een test op een echte ketel.

## Schermafbeeldingen

Deze gebruiken verzonnen voorbeeldgegevens, geen echt huis.

![Het Emthera-dashboard in Home Assistant: de huiskaart, de ruimtes, vandaag en het huis](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-1414-nl.png)

<details>
<summary>Meer schermafbeeldingen</summary>

![Tabblad Ketel: wat de ketel nu doet, daarna wat je eerst nodig hebt](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-boiler-1414-nl.png)

![Tabblad Leren: wat de Hub weet, de stookcurve en gisteren in cijfers](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-learning-1414-nl.png)

![Het dashboard op een telefoon in het donkere thema](https://raw.githubusercontent.com/dielessen/emthera-ha/main/docs/img/screenshots/ha-dashboard-phone-dark-1414-nl.png)

</details>

## Installeren

1. Zet de Hub klaar en verbind hem met je wifi en je MQTT-broker. De [handleiding](https://emthera.nl/handleiding)
   legt uit hoe.
2. Open in Home Assistant Instellingen → Marketplace. In 2026.11 heet die "Marktplaats". Kies rechtsboven "Toevoegen via link" en vul `https://github.com/dielessen/emthera-ha` in.
   Vraagt hij een type, kies dan Integration.

   "Toevoegen via link" vraagt een GitHub-account dat met de Marketplace is verbonden. Zoek Emthera, kies Installeren en
   herstart Home Assistant. Home Assistant 2026.10 heeft geen Marketplace.
   Kopieer daar `custom_components/emthera` uit de [nieuwste versie](https://github.com/dielessen/emthera-ha/releases) met de hand. Herstart daarna.
3. Ga naar Instellingen → Apparaten en diensten → Integratie toevoegen → Emthera en volg de stappen.

De Hub begeleidt je daarna verder. Hij regelt je ketel pas nadat je dat bevestigt. Daarna kun je een korte
ketel-test doen.

Heb je EMS, dan mag je oude thermostaat blijven zitten tot je bevestigt. De Hub kan er eerst naast draaien en vraagt
de ketel dan niet om warmte. Met OpenTherm neemt de Hub de plek van je oude thermostaat in. Je huis wordt dan niet
verwarmd tot je bevestigt.

## Kom je van OpenThermostat?

Emthera heette eerst OpenThermostat. De integratie heeft een nieuwe repository. Je werkt daarom niet bij. Je verhuist
naar de nieuwe.

Je apparaten, entiteiten en geschiedenis blijven zoals ze zijn. Je instellingen, geleerde gegevens en automatiseringen
blijven ook.

De Marketplace kan een integratie met een nieuwe naam niet bijwerken. Kies niet Bijwerken of Installeren bij de oude
OpenThermostat-vermelding. De stappen staan op de [voorpagina van de oude repository](https://github.com/dielessen/openthermostat-ha) (Engels).


## Hulp en meer informatie

- [Handleiding van de Hub](https://emthera.nl/handleiding)
- [Ketels](https://github.com/dielessen/emthera-ha/blob/main/docs/BOILERS.md) en [apparaten waarmee het werkt](https://github.com/dielessen/emthera-ha/blob/main/docs/DEVICES.nl.md)
- [Release-opmerkingen](https://github.com/dielessen/emthera-ha/blob/main/RELEASE-NOTES.md) (Engels)

Vragen of problemen? [Open een issue](https://github.com/dielessen/emthera-ha/issues). Het helpt om de diagnostiek en de softwareversie van de Hub
erbij te zetten. De diagnostiek vind je onder Instellingen → Apparaten en diensten → Emthera → ⋮ → Diagnostiek
downloaden.

## Open source, en wat niet

Deze integratie is open source (MIT-licentie, zie [LICENSE](https://github.com/dielessen/emthera-ha/blob/main/LICENSE)). De software van de Hub zelf is
niet open source. Elke versie hier is precies het uitgebrachte pakket van die versie, gecontroleerd met zijn
SHA-256-lijst.

Emthera is een onafhankelijk project. Het is niet gemaakt of ondersteund door BBQKees Electronics. Het begon als
[OpenThermostat van Pawel Filipczak / intuibase](https://github.com/intuibase/open_thermostat). Verdere ontwikkeling en
releases zijn van Emthera.
