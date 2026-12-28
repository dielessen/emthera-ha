# Apparaten: wat Emthera leest, en hoe zeker we dat weten

> **De software van de Hub en de hoofdrepository van het project zijn niet openbaar.** De software van de Hub staat niet op GitHub.
> Op [emthera.nl/firmware](https://emthera.nl/firmware) staat waar je die vandaan haalt. De handleiding van de Hub
> staat op [emthera.nl/handleiding](https://emthera.nl/handleiding). Een paar verwijzingen naar
> pagina's die niet openbaar zijn hebben geen link. Vragen of problemen: [open een issue](https://github.com/dielessen/emthera-ha/issues).

[English](DEVICES.md)

Emthera werkt met apparaten van veel merken. Deze pagina zegt welke routes voor elk apparaat werken, welke
apparaten we getest hebben en hoe: **bevestigd met een echte opname** (wat een echt apparaat stuurde, bewaard als
test), of **gemaakt uit de apparaatbeschrijving, nog niet bevestigd** (gemaakt uit wat Zigbee2MQTT of Home Assistant
zegt dat het apparaat stuurt). Elk apparaat in de tabel hieronder is een test die bij elke build draait, dus een
wijziging waardoor het niet meer gelezen wordt valt op vóór een release.

Staat je apparaat er niet in, of wordt het niet goed gelezen? [Een apparaat aanmelden: stuur een opname](ADD-A-DEVICE.nl.md).
Het kost een paar minuten, en vanaf dan wordt elke build getest tegen jouw apparaat.

## Elk apparaat, via Home Assistant

Deze routes hangen niet af van het merk:

- **Radiatorkraan**: elke kraan die Home Assistant kent als `climate`-entiteit (ZHA, Z-Wave, Zigbee2MQTT, Shelly, een
  cloudintegratie). Kies hem in het formulier van de ruimte, onderdeel Radiatorkranen; Home Assistant stuurt hem dan
  volgens de regels van de Hub. Zijn gewenste temperatuur komt uit `temperature` van de entiteit, of uit
  `target_temp_low` als het apparaat alleen een temperatuurbereik heeft. Zijn batterij komt van een batterijsensor
  op hetzelfde apparaat, zijn stand van een standsensor als hij die heeft.
- **Instellen met** (de thermostaat of knop waarmee je een ruimte instelt): elke `climate`-, `number`- of
  `input_number`-entiteit. Een thermostaat met alleen een temperatuurbereik (zoals de Bosch Room thermostat II) werkt
  via zijn `target_temp_low`.
- **Thermometer**: elke temperatuursensor in Home Assistant, of een Bluetooth-thermometer die de Hub zelf hoort
  (pvvx, Shelly H&T, Xiaomi). Een [Zigbee-thermometer](#zigbee-apparaten-aan-de-hub-koppelen) die aan de Hub gekoppeld is werkt ook.
- **Een thermometer die geen nieuwe temperatuur meldt** (integratie 1.4.14). Via Home Assistant telt hij nog mee
  zolang zijn apparaat vocht, luchtdruk, batterij of spanning meldt. Zo'n melding mag hoogstens drie uur oud zijn.
  Dit duurt hoogstens tien uur na de laatste temperatuurmelding.
  - Het stopt als de ruimte drie uur achter elkaar om warmte vraagt. De thermometer telt weer mee na zijn volgende
    temperatuurmelding.
  - Heeft de ruimte een tweede werkende thermometer? Dan geldt de oude regel van drie uur.
  - Een apparaat met meer dan één thermometer krijgt deze extra tijd niet.
  - De keerzijde: zit een temperatuur vast, dan kan een ruimte langer dan vroeger te warm of te koud worden.

## Zigbee2MQTT-kranen die de Hub zelf stuurt

Voor de kraanmodellen die hij kent (Bosch BTH-RA, Sonoff TRVZB, Sonoff TRV Gen2, Tuya TV02) praat de Hub zelf met
Zigbee2MQTT op dezelfde MQTT-broker, ook als Home Assistant weg is. Kies voor elke andere Zigbee2MQTT-kraan **Anders
(alleen gewenste temperatuur)**. Die leest de gangbare namen in deze volgorde en gebruikt de eerste die de kraan stuurt:

- gewenste temperatuur: `occupied_heating_setpoint`, dan `current_heating_setpoint`; de Hub schrijft de
  gewenste temperatuur onder de naam die de kraan zelf gebruikt;
- stand: `position`, dan `pi_heating_demand`; alleen getoond, de ketel rekent nooit op de stand van een kraan die de
  Hub niet kent;
- batterij: `battery` (een percentage) en `battery_low` (een melding);
- modus: `system_mode`, dan `preset`; alleen om te zien dat iemand de kraan heeft uitgezet, die de Hub dan met rust
  laat.

Een bericht dat de Hub niet kan lezen (te groot, afgebroken, geen apparaatstatus) valt nooit weg: de pagina
**Diagnose → Diagnose en systeemlog** van de Hub en het tabblad **Diagnose** in Home Assistant zeggen "Berichten die de Hub niet kon lezen sinds hij startte: 3, laatste: zigbee2mqtt/…, te groot (7,1 KB)". Zet die regel in je melding.

## Een Shelly-radiatorkraan rechtstreeks met de Hub koppelen

De Hub kan een Shelly-radiatorkraan zelf koppelen, zonder Shelly-gateway en zonder de app van Shelly. Je koppelt hoogstens acht kranen zo.

**Wat je nodig hebt**

- Een Shelly BLU TRV, een Shelly-radiatorkraan met Bluetooth.
- Software 1.5.0 of nieuwer op de kraan. Dat staat ook op het eerste scherm: "De kraan heeft software 1.5.0 of nieuwer nodig. Werk hem eerst bij met de app van Shelly." Is de kraan ouder, dan zegt de Hub: "Deze kraan heeft te oude software. Werk hem bij met de app van Shelly (nodig: 1.5.0 of nieuwer) en zoek daarna opnieuw."
- Een ruimte in de Hub. Staat er nog geen, voeg die dan eerst toe op de pagina **Ruimtes**.

**Koppelen**

1. Open **Instellingen → Apparaten** en tik op **Apparaat toevoegen**. Kies **Radiatorkraan**.
2. Leg de kraan naast de Hub. Tik op **Zoeken**.
3. Kies je kraan. Zie je meer kranen? Dat zijn andere Shelly-kranen in huis. Die van jou ligt naast de Hub en staat bovenaan.
4. Druk één keer kort op de knop van de kraan. Tik daarna op **Koppelen**. De kraan staat na de druk 30 seconden klaar om te koppelen.
5. Vraagt de kraan om een code? Vul die in. Je vindt hem in de handleiding van de kraan.
6. Geef de kraan een naam en een ruimte en tik op **Opslaan**.

Je kraan staat nu in de lijst van **Apparaten**, en in zijn ruimte. De Hub zet het aansturen van de kranen in die ruimte zelf aan. Stuurt de Hub de kranen aan, dan staat er: "Opgeslagen. De Hub stuurt de kranen in (de ruimte) nu aan." Anders staat er: "Opgeslagen. De Hub stuurt de kranen pas aan als hij ook de ketel aanstuurt. Dat doet hij nu niet." Stuurt de Hub de ketel niet zelf aan, dan houdt een kraan zijn laatste temperatuur. Hingen er in die ruimte al kranen die de Hub bewust niet aanstuurde, dan stuurt hij die vanaf nu ook aan. Uitzetten kan op de pagina van de ruimte.

**Als het niet lukt**

- "Geen kraan gevonden." Leg de kraan naast de Hub, controleer of er een batterij in zit en zoek opnieuw.
- "Koppelen is niet gelukt." Druk één keer op de knop van de kraan en probeer het opnieuw.
- Lukt het twee keer niet, dan staat er: "Zet de kraan terug naar de fabrieksinstelling: houd de knop 30 seconden ingedrukt. De kraan vergeet dan al zijn instellingen."
- "Deze kraan vraagt om een code die de Hub niet kan gebruiken." Zo'n kraan kun je wel via een Shelly-gateway gebruiken: voeg de gateway toe bij **Shelly-apparaat**.
- "Je hebt al 8 kranen rechtstreeks met de Hub gekoppeld. Meer kan niet." Dit staat er al voor het zoeken. Verwijder eerst een kraan in de lijst.

**Een kraan die eerst achter een Shelly-gateway hing**

Na het koppelen vraagt de Hub: "Had je deze kraan al in gebruik via de Shelly-gateway? Kies dan welke kraan het was." De ruimte en de instellingen gaan mee en de oude kraan gaat uit zijn ruimte. De oude kraan staat dan nog wel bij de gateway. Open **Apparaten**, tik op de gateway en haal de oude kraan daar weg met de knop ×. Doe je dat niet, dan staat de kraan twee keer in de lijst.

**Wat de toestand van een kraan betekent**

Elke kraan in de lijst van **Apparaten** heeft een toestand; is die niet goed, dan staat hij er kort bij. Tik op de kraan voor de uitleg.

| Toestand | Wat het betekent | Wat je doet |
| --- | --- | --- |
| Bluetooth werkt nu niet | Bluetooth van de Hub werkt nu niet, dus de kraan krijgt geen nieuwe temperatuur. | Blijft dat zo, start de Hub dan opnieuw. |
| Eigen wifi-netwerk aan | De Hub zendt nu zijn eigen wifi-netwerk uit, dus de kraan krijgt geen nieuwe temperatuur. | Niets. Het werkt weer zodra de Hub op je eigen netwerk zit. |
| Nieuwe software nodig | De kraan heeft te oude software en is niet meer aan de Hub gekoppeld. | Werk de kraan bij met de app van Shelly en koppel hem daarna opnieuw. |
| Opnieuw koppelen nodig | De kraan is niet meer aan de Hub gekoppeld. | Tik op **Opnieuw koppelen**. |
| Vandaag niet meer bijgesteld | De Hub heeft de kraan vandaag al vaak bijgestuurd en spaart de batterij. De kraan houdt zijn laatste temperatuur. | Niets. |
| Antwoordt niet | De Hub probeerde twee keer achter elkaar deze kraan een opdracht te sturen en kreeg geen antwoord. | Controleer de batterij. Helpt dat niet, dan staat de kraan misschien te ver van de Hub. |
| Nu niet gehoord | De Hub luistert nu niet naar Bluetooth en hoort deze kraan daarom niet. | Zet bij **Instellingen → Systeem → Netwerk → Geavanceerd** de Bluetooth-scantijd (s) op 1 seconde of meer. Of tik op **Naar Netwerk**. |
| Al ... niet gehoord | De Hub heeft de kraan al een tijd niet gehoord. | Controleer de batterij. Helpt dat niet, dan staat de kraan misschien te ver van de Hub. |

**Opnieuw koppelen en een kraan verwijderen**

Tik in de lijst op de kraan. Daar staan **Opnieuw koppelen** en **Kraan verwijderen**. Bij opnieuw koppelen kies je dezelfde kraan weer; hij houdt zijn naam en zijn ruimte. Bij verwijderen haalt de Hub de kraan uit zijn ruimte weg. Wil je hem weer gebruiken, dan koppel je hem opnieuw. Een kraan die de Hub vergeten is, staat nog in de lijst met de toestand die erbij hoort.

**Na de update naar 1.4.14**

Heb je op versie 1.4.13 een kraan rechtstreeks met de Hub gekoppeld? Dan staat er **Opnieuw koppelen nodig**. Tik op de kraan en daarna op **Opnieuw koppelen**.

**Wat niet kan**

- Een kraan die rechtstreeks met de Hub gekoppeld is, kan in deze versie alleen een radiatorkraan zijn.
- Openhouden werkt alleen bij een kraan achter een Shelly-gateway. Staat het aan voor de oude kraan, dan weigert de Hub het verplaatsen. Zet dan op de pagina **Ruimtes**, in die ruimte, "Deze radiator openhouden als weg voor het water" uit.
- De kraan van de verdeler blijft aan zijn gateway.
- De Hub weet niet hoe ver deze kraan openstaat. Hij geeft de kraan alleen een temperatuur.

## Zigbee-apparaten aan de Hub koppelen

De Hub kan een Zigbee-radiatorkraan of Zigbee-thermometer zelf koppelen. Je hebt geen Zigbee2MQTT en geen Home Assistant nodig. Je koppelt op de pagina van de Hub, niet vanuit Home Assistant.

Voor een Shelly-kraan is **Radiatorkraan** hierboven de gewone weg. Kies Zigbee voor een Zigbee-thermometer, een andere Zigbee-kraan, of een Shelly-kraan die je via Zigbee wilt.

**Wat je nodig hebt**

- Een Zigbee-kraan of Zigbee-thermometer. Geprobeerd zijn de Shelly BLU TRV en de Sonoff SNZB-02LD, op een printplaat op het bureau. Andere apparaten zijn niet geprobeerd.
- Nieuwe software voor de radiochip. Die installeer je één keer, met één druk.
- Een ruimte in de Hub, of een Zigbee-thermometer om een nieuwe ruimte mee te maken.

**Koppelen**

1. Open Instellingen → Apparaten en tik op Apparaat toevoegen. Kies Zigbee-apparaat.
2. Zegt het scherm dat de radiochip eerst nieuwe software nodig heeft? Tik op Naar Software bijwerken en daarna op Radiochip bijwerken. Kom terug als dat klaar is.
3. Leg het apparaat bij de Hub en tik op Koppelen starten.
4. Zet het apparaat in de koppelstand. Bij een Shelly-kraan druk je drie keer kort op de resetknop, maar één keer die reeks. Bij een Sonoff-thermometer houd je de knop onder het batterijdeksel 5 seconden ingedrukt.
5. Kies een ruimte voor het apparaat. Tik daarna op Opslaan.

![Zigbee-apparaat koppelen: bij een thermometer is Nieuwe ruimte gekozen, met de naam van de ruimte](img/screenshots/hub-zigbee-new-room-1414-nl.png)

**Een nieuwe ruimte met een Zigbee-thermometer**

Bij een thermometer kun je ook Nieuwe ruimte kiezen en de Naam van de ruimte invullen. De nieuwe ruimte staat op radiatoren. Heb je daar vloerverwarming? Pas dat aan bij Ruimtes.

Voeg je een ruimte toe bij Ruimtes, dan kun je ook Zigbee-thermometer als bron kiezen. Die keuze zie je als een gekoppelde thermometer nog geen ruimte heeft.

Koppel je een kraan terwijl er nog geen ruimte is? Dan zegt de Hub: "Koppel eerst een thermometer en geef die een nieuwe ruimte. Kies daarna die ruimte voor deze kraan."

De Hub neemt hoogstens 8 Zigbee-apparaten aan. Een apparaat zonder ruimte gaat na een tijd vanzelf uit het netwerk. Een Zigbee-kraan regelt met zijn eigen temperatuursensor. De thermometer van de ruimte bepaalt of de ruimte warmte vraagt aan de ketel. Wil je een apparaat weghalen, tik dan in de lijst op het apparaat en daarna op Verwijderen.

Een Zigbee-kraan op batterijen slaapt. Een opdracht komt daarom soms pas na een paar minuten aan. Staat de kraan op uit terwijl de ruimte warmte wil? Dan zet de Hub hem weer op verwarmen.

Blijft de kraan toch uit? Dan staat op het Overzicht: "De kraan in {ruimte} staat op de kraan zelf uit. Kijk bij Apparaten."

**Zigbee opnieuw beginnen**

Open **Diagnose → Diagnose en systeemlog** en tik onder Zigbee op **Opnieuw beginnen**. Dit wist het Zigbee-netwerk en verwijdert al je Zigbee-apparaten. Koppel daarna elk apparaat opnieuw. Je Bluetooth-kranen blijven.

**Software voor de radiochip**

De radiochip is er alleen voor Zigbee. Zijn software reist mee in de software van de Hub, dus je downloadt niets.

Staat er op Software bijwerken bij Radiochip dat er nieuwe software klaarstaat, tik dan op Radiochip bijwerken. Tot de update klaar is, werken je Zigbee-apparaten niet. Je Bluetooth-kranen en de verwarming gaan gewoon door.

## De apparatentabel

De tabel wordt gemaakt uit de testverzameling (`test/fixtures/devices/`) door `tools/dev/device_matrix.py`, dus hij
zegt precies wat de tests bevatten.

<!-- BEGIN device matrix: generated by tools/dev/device_matrix.py from test/fixtures/devices; do not edit -->

### Radiatorkranen

| Apparaat | Hoe aangesloten | Status | Wat de Hub leest | Bekende beperkingen |
| --- | --- | --- | --- | --- |
| Bosch BTH-RA (Radiator thermostat II) | Zigbee2MQTT, door de Hub gelezen als `bosch_bth_ra` of als climate-entiteit in Home Assistant | Gemaakt uit de apparaatbeschrijving, nog niet bevestigd | gewenste temperatuur; stand; batterij %; eigen temperatuur; modus | operating_mode pause is zijn eigen raamdetectie: de Hub laat die met rust. |
| Sonoff TRV Gen2 (TRV-ZBT) | Zigbee2MQTT, door de Hub gelezen als `sonoff_trv_zbt` | Bevestigd met een echte opname | gewenste temperatuur; batterij %; eigen temperatuur; modus; sensorkeuze | De stand is niet uit te lezen: heating/idle_valve_position zijn grenzen, geen terugmelding; daarom is hij niet op stand te sturen en stuurt de Hub hem bewust op temperatuur. Vraagt Zigbee2MQTT 2.12.1 of nieuwer. Zijn hele status is 2,2-2,4 KB: gelezen sinds software 1.4.4 (tot 6 KB); software 1.4.3 liet hem vallen (#15). |
| Sonoff TRV Gen2 (TRV-ZBT), update on offer | Zigbee2MQTT, door de Hub gelezen als `sonoff_trv_zbt` | Bevestigd met een echte opname | gewenste temperatuur; batterij %; eigen temperatuur; modus; sensorkeuze | De stand is niet uit te lezen: heating/idle_valve_position zijn grenzen, geen terugmelding; daarom is hij niet op stand te sturen en stuurt de Hub hem bewust op temperatuur. Vraagt Zigbee2MQTT 2.12.1 of nieuwer. Zijn hele status is 2,2-2,4 KB: gelezen sinds software 1.4.4 (tot 6 KB); software 1.4.3 liet hem vallen (#15). |
| Sonoff TRVZB | Zigbee2MQTT, door de Hub gelezen als `sonoff_trvzb` of als climate-entiteit in Home Assistant | Gemaakt uit de apparaatbeschrijving, nog niet bevestigd | gewenste temperatuur; batterij %; eigen temperatuur; modus; sensorkeuze | De stand is niet uit te lezen (valve_opening_degree is een grens); gestuurd op temperatuur. Oudere Zigbee2MQTT noemt de sensorkeuze external/internal: de Hub leest beide. |
| Tuya TV02 (TS0601) | Zigbee2MQTT, door de Hub gelezen als `tuya_tv02` of als climate-entiteit in Home Assistant | Gemaakt uit de apparaatbeschrijving, nog niet bevestigd | gewenste temperatuur; melding batterij bijna leeg; eigen temperatuur; modus | Alleen een melding batterij bijna leeg, geen percentage. De stand is niet uit te lezen; gestuurd op temperatuur. |

### Instelapparaten

| Apparaat | Hoe aangesloten | Status | Wat de Hub leest | Bekende beperkingen |
| --- | --- | --- | --- | --- |
| Bosch Room thermostat II (BTH-RM) | Zigbee2MQTT of een andere integratie, als climate-entiteit in Home Assistant | Bevestigd met een echte opname | gewenste temperatuur uit `target_temp_low` (alleen een temperatuurbereik) | Alleen een temperatuurbereik (supported_features 386): de gewenste temperatuur is target_temp_low (de occupied_heating_setpoint van de Bosch), target_temp_high zijn koelinstelling; zo gelezen sinds integratie 1.3.0, op de ruimtekaart sinds 1.4.4 (#16). De Hub-test leest zijn Zigbee2MQTT-status ook als een onbekende kraan (model generic). |

### Thermometers

| Apparaat | Hoe aangesloten | Status | Wat de Hub leest | Bekende beperkingen |
| --- | --- | --- | --- | --- |
| Aqara Climate Sensor W100 (TH-S04D) | Zigbee2MQTT of een andere integratie, via zijn temperatuursensor in Home Assistant | Bevestigd met een echte opname | ruimtetemperatuur via Home Assistant | De Hub-test leest zijn Zigbee2MQTT-status ook als een onbekende kraan (model generic): gewenste temperatuur, batterij, modus. |
| Sonoff SNZB-02B | Zigbee2MQTT of een andere integratie, via zijn temperatuursensor in Home Assistant | Bevestigd met een echte opname | ruimtetemperatuur via Home Assistant | geen bekend |
| Sonoff SNZB-02UL | Zigbee2MQTT of een andere integratie, via zijn temperatuursensor in Home Assistant | Bevestigd met een echte opname | ruimtetemperatuur via Home Assistant | geen bekend |

### Ketels

| Apparaat | Hoe aangesloten | Status | Wat de Hub leest | Bekende beperkingen |
| --- | --- | --- | --- | --- |
| Nefit EcomLine HRC 22H | EMS Classic achter een Bosch EasyControl Adapter (0x08) | Bevestigd met een echte opname | De berichten 0x18 en 0x34 van de ketel met een tapbeurt en een warmhoudbeurt (test_dhw_episodes); de Hub stuurt hem sinds 1.0. | geen bekend |
| Nefit TopLine AquaPower+ HRC 25/CW6 | EMS Classic, rechtstreeks op EMS (product 115, versie 3.6), met een boiler (voorraadvat) | Bevestigd met een echte opname | De berichten 0x18 en 0x34 van de ketel, warm water met een voorraadvat (test_dhw_episodes). | Alleen de regels 0x18 en 0x34 van de ketel uit de opname staan hier. |

<!-- END device matrix -->

### Eén apparaat per adres op de EMS-draden

Op de EMS-draden heeft elk apparaat een eigen adres. De Hub gebruikt er één. Gebruikt een ander apparaat hetzelfde adres? Dan stuurt de Hub niets meer naar de ketel.

Dat kan een EMS-ESP zijn of het gereedschap van een monteur. De Hub zegt dan *Een ander apparaat aan je ketel gebruikt hetzelfde adres als de Hub*. Daar staat ook een knop Hub herstarten.

Haal eerst de stekker van de ketel eruit en koppel dat apparaat los. Steek de stekker er weer in en tik op Hub herstarten. Twijfel je? Vraag het je installateur.

De Hub probeert het ook zelf opnieuw als dat apparaat tien minuten stil is. Dat doet hij hoogstens drie keer na elke start. Daarna staat de knop Weer regelen op de pagina van de Hub. In Home Assistant staat hij bij het apparaat van de Hub.

Kun je dat apparaat niet loskoppelen? Geef de Hub dan een ander adres. Tik op Adres kiezen, of ga naar Instellingen → Installatie → Installatie doorlopen, bij *Adres van de Hub op EMS*. Na het opslaan herstart de Hub zelf.

Dat veld is er alleen op een Hub met een EMS-ketel. Het kan zolang de Hub de ketel niet regelt. Het kan ook zolang een ander apparaat het adres van de Hub gebruikt. Dan stuurt de Hub toch niets.

Op een nieuw adres moet je opnieuw bevestigen dat de Hub de ketel mag regelen. Pas daarna regelt hij. Een andere verbinding houdt het bewaarde adres.

Ga je terug naar oudere software? Dan geldt weer het oude adres. Een apparaat op dat adres kan de Hub dan weer stilzetten. Na een nieuwe update start de Hub weer op het bewaarde adres.

*Voor de installateur:* ga je onder het slot van het nieuwe adres terug naar het oude? Dan geldt de bevestiging van het oude adres meteen weer. De ketel kan dan nog een warmtevraag van het nieuwe adres vasthouden.
