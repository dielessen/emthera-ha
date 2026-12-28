/* Installation, part Share data with Emthera (TESTER-AUTO-5): the block that shows what the Hub does with the boiler's data in plain words, asks the one
   question again when the permission is off, switches it off and changes the pick. Home Assistant sends nothing: the Hub does, and this block only
   talks to the Hub's routes through the actions share_state, share_permission and share_pick (settings_share.py). It is shown only for a Hub that
   answers with a sharing document: the old gateway, a Hub without the routes, a boiler link without a collector and a Hub that cannot be reached
   show nothing. The permission text is the model's own (settings_share.py reads share_format/consent_auto.json); the sentences below are the same words as
   the Hub's own pages (data/html/ui-messages-share.js). Loaded by the panel with the other section modules (settings.SECTION_MODULES); it hands its
   block to its section through window.OpenThermostatSettingsParts, and the section registers once it is here. */
const TEXTS = {
 nl: {
  'Waiting': 'Wacht',
  'Choose your boiler yourself': 'Kies zelf je ketel',
  'Boiler brand': 'Merk',
  'Boiler type': 'Type',
  'Choose a brand': 'Kies een merk',
  'Choose a type': 'Kies een type',
  'Brand and type of your boiler': 'Merk en type van je ketel',
  'Use at most 40 characters: letters, digits, spaces and - / .': 'Gebruik hoogstens 40 tekens: letters, cijfers, spaties en - / .',
  'Your Hub still has older software. Update it first. Then you can say yes here.': 'Je Hub heeft nog oudere software. Werk hem eerst bij. Daarna kun je hier ja zeggen.',
  'What you type here stays on the Hub: it is not sent.': 'Wat je hier typt, blijft op de Hub: het wordt niet verstuurd.',
  'My boiler is not in the list': 'Mijn ketel staat er niet bij',
  'Choose from the list instead': 'Kies toch uit de lijst',
  'Choose the type of your boiler too, or leave the brand empty.': 'Kies ook het type van je ketel, of laat het merk leeg.',
  'The Hub did not accept this choice.': 'De Hub nam deze keuze niet aan.',
  'The Hub could not save this. Try again.': 'De Hub kon dit niet bewaren. Probeer het opnieuw.',
  'What is sent?': 'Wat wordt er gestuurd?',
  'This version of the Hub does not send anything yet: nothing leaves your home. Your choice is remembered.': 'Deze versie van de Hub verstuurt nog niets: er verlaat niets je huis. Je keuze wordt wel onthouden.',
  'Share data with Emthera': 'Gegevens delen met Emthera',
  'Sharing on': 'Delen aan',
  'Sharing off': 'Delen uit',
  'The Hub records nothing and sends nothing.': 'De Hub legt niets vast en verstuurt niets.',
  'You do not share anything. You can switch this on whenever you like.': 'Je deelt niets. Je kunt dit aanzetten wanneer je wilt.',
  'Brand and type': 'Merk en type',
  'Read': 'Gelezen',
  'Seen': 'Gezien',
  'You chose: {boiler}': 'Jij koos: {boiler}',
  'Not read yet. The Hub reads them as soon as the boiler passes them on.': 'Nog niet gelezen. De Hub leest ze zodra de ketel ze doorgeeft.',
  'The boiler heats': 'De ketel verwarmt',
  'Not seen yet. This comes by itself as soon as the boiler heats.': 'Nog niet gezien. Dat komt vanzelf zodra de ketel verwarmt.',
  'The boiler makes hot water': 'De ketel maakt warm water',
  'Not seen yet. This comes by itself as soon as someone uses hot water.': 'Nog niet gezien. Dat komt vanzelf zodra iemand warm water gebruikt.',
  'Sending boiler data': 'Ketelgegevens versturen',
  'The Hub sends a daily report every night.': 'De Hub stuurt elke nacht een dagverslag.',
  'Not sent yet': 'Nog niet',
  'Soon': 'Straks',
  'Busy': 'Bezig',
  'Sent': 'Verstuurd',
  'Not accepted': 'Niet aangenomen',
  'Given up': 'Opgegeven',
  'This version of the Hub does not send anything yet.': 'Deze versie van de Hub verstuurt nog niets.',
  'Nothing leaves your home.': 'Er verlaat niets je huis.',
  'This starts by itself as soon as everything has been seen.': 'Dat gaat vanzelf zodra alles gezien is.',
  'The Hub has enough measurements and sends them by itself.': 'De Hub heeft genoeg metingen en verstuurt ze vanzelf.',
  'The Hub is sending the data now.': 'De Hub verstuurt de gegevens nu.',
  'Sent on {date}.': 'Verstuurd op {date}.',
  'Emthera did not accept the data of {date}.': 'Emthera heeft de gegevens van {date} niet aangenomen.',
  'Emthera did not accept the data.': 'Emthera heeft de gegevens niet aangenomen.',
  'The Hub gave up sending the data.': 'De Hub heeft het versturen opgegeven.',
  'Stopped': 'Gestopt',
  'This version of the Hub software can no longer share. After an update it can again; the heating does not notice it.': 'Deze versie van de Hub-software kan niet meer delen. Na een update kan het weer; het verwarmen merkt er niets van.',
  'Sent on {date}. The Hub is waiting for better measurements.': 'Verstuurd op {date}. De Hub wacht op betere metingen.',
  'The data was sent on {date}. The Hub still waits for one half hour with both: heating and hot water. It then sends once more by itself.': 'De gegevens zijn verstuurd op {date}. De Hub wacht nog op één half uur met beide: verwarmen en warm water. Daarna verstuurt hij ze vanzelf nog één keer.',
  'Sharing is off. Switch it on to share the name of your boiler.': 'Delen staat uit. Zet het aan om de naam van je ketel te delen.',
  'The Hub waits at most {n} more days for better measurements.': 'De Hub wacht hoogstens nog {n} dagen op betere metingen.',
  'The Hub waits at most 1 more day for better measurements.': 'De Hub wacht hoogstens nog 1 dag op betere metingen.',
  'This boiler connection cannot share data yet.': 'Deze ketelaansluiting kan nog geen gegevens delen.',
  'The Hub is busy. Try again in a moment.': 'De Hub is bezig. Probeer het zo opnieuw.',
  'The Hub records by itself. You do not have to do anything. This can take a few days.': 'De Hub neemt zelf op. Jij hoeft niets te doen. Dit kan een paar dagen duren.',
  'The Hub waits for one half hour with both: heating and hot water.': 'De Hub wacht op één half uur met beide: verwarmen en warm water.',
  'If none comes, in {n} days it sends what it has, if usable.': 'Komt dat niet, dan stuurt hij over {n} dagen wat hij heeft, als dat bruikbaar is.',
  'If none comes, tomorrow it sends what it has, if usable.': 'Komt dat niet, dan stuurt hij morgen wat hij heeft, als dat bruikbaar is.',
  'If none comes, today it sends what it has, if usable.': 'Komt dat niet, dan stuurt hij vandaag wat hij heeft, als dat bruikbaar is.',
  'The Hub has not recorded a full half hour yet.': 'De Hub heeft nog geen vol half uur opgenomen.',
  'The Hub could not send the data yet. It will try again later.': 'De Hub kon de gegevens nog niet versturen. Hij probeert het later opnieuw.',
  'Sending did not work on {date}. The Hub tries again later.': 'Versturen lukte niet op {date}. De Hub probeert het later opnieuw.',
  'Sending did not work. The Hub tries again later.': 'Versturen lukte niet. De Hub probeert het later opnieuw.',
  'Thank you. You do not have to do anything more.': 'Dank je wel. Je hoeft verder niets te doen.',
  'There is nothing you can do about this yourself. If you want us to look into it, send us the reference below.': 'Hier kun je zelf niets aan doen. Wil je dat wij ernaar kijken, stuur ons dan de verwijzing hieronder.',
  'There is nothing you can do about this yourself.': 'Hier kun je zelf niets aan doen.',
  'With this data Emthera can see what your boiler can do.': 'Met deze gegevens kan Emthera zien wat jouw ketel kan.',
  'Something may have arrived already. You can have it deleted here.': 'Misschien is er al iets aangekomen. Dat kun je hier laten wissen.',
  'Delete what I shared': 'Wis wat ik heb gedeeld',
  'Our server deletes your daily reports and what waits once your request arrives. Our computer follows later, sometimes by hand.': 'Onze server wist je dagverslagen en wat nog wacht zodra je verzoek aankomt. Onze computer volgt later, soms met handwerk.',
  'A line with the date and check numbers stays, with no end date. Those numbers are worked out from your codes.': 'Er blijft zonder einddatum een regel met de datum en controlegetallen. Die getallen zijn uit je codes berekend.',
  'Sharing is also switched off.': 'Het delen gaat ook uit.',
  'Yes, delete': 'Ja, wissen',
  'Try sending again': 'Opnieuw proberen',
  'Your request to delete is ready. The Hub sends it by itself.': 'Je verzoek om te wissen staat klaar. De Hub verstuurt het vanzelf.',
  'This version of the Hub does not send anything yet. Your request stays.': 'Deze versie van de Hub verstuurt nog niets. Je verzoek blijft staan.',
  'The Hub is sending your request now.': 'De Hub verstuurt je verzoek nu.',
  'Your request to delete was sent on {date}.': 'Je verzoek om te wissen is verstuurd op {date}.',
  'Your request to delete was sent.': 'Je verzoek om te wissen is verstuurd.',
  'The Hub no longer records anything.': 'De Hub legt niets meer vast.',
  'Once it has been sent, you can switch sharing on again.': 'Zodra het verstuurd is, kun je het delen weer aanzetten.',
  'Your request to delete has not been sent yet. After that you can switch sharing on again.': 'Je verzoek om te wissen is nog niet verstuurd. Daarna kun je het delen weer aanzetten.',
  // S1 (pakket 13): an OpenTherm Hub, as the Hub's own page says it (data/html/ui-messages-share.js, the same Dutch)
  'The boiler\'s numbers': 'De nummers van je ketel',
  'Read out': 'Uitgelezen',
  'Reading the boiler': 'Wordt uitgelezen',
  'The Hub has not read out your boiler yet and does not start by itself. Start it with \'Read everything\' on the Hub under Diagnostics → All boiler data. After that the Hub sends the result by itself.': 'De Hub heeft je ketel nog niet uitgelezen en begint daar niet vanzelf mee. Start het met \'Alles uitlezen\' op de Hub onder Diagnose → Alle ketelgegevens. Daarna verstuurt de Hub de uitkomst vanzelf.',
  'The Hub has no memory free to read out your boiler. The heating works as usual.': 'De Hub heeft geen geheugen vrij om je ketel uit te lezen. De verwarming werkt gewoon.',
  'The data about sharing cannot be read right now.': 'De gegevens over delen zijn nu niet te lezen.',
  'Not read out yet': 'Nog niet uitgelezen',
  'The Hub waits until it has read out all the numbers of your boiler. This takes 20 to 35 minutes and happens by itself.': 'De Hub wacht tot hij alle nummers van je ketel heeft uitgelezen. Dat duurt 20 tot 35 minuten en gebeurt vanzelf.',
  'Reading the boiler has stopped and does not start again by itself. Start it again with \'Read everything\' on the Hub under Diagnostics → All boiler data. After that the Hub sends the result by itself.': 'Het uitlezen van de ketel is gestopt en begint niet vanzelf opnieuw. Start het opnieuw met \'Alles uitlezen\' op de Hub onder Diagnose → Alle ketelgegevens. Daarna verstuurt de Hub de uitkomst vanzelf.',
  'Sent on {date}. The Hub is waiting until it has read out all the numbers of your boiler.': 'Verstuurd op {date}. De Hub wacht tot hij alle nummers van je ketel heeft uitgelezen.',
  'The Hub has read out your boiler and sends it by itself.': 'De Hub heeft je ketel uitgelezen en verstuurt het vanzelf.',
  'This starts by itself once the Hub has read out the numbers of your boiler.': 'Dat gaat vanzelf zodra de Hub de nummers van je ketel heeft uitgelezen.',
  'The data was sent on {date}. The Hub still waits until it has read out all the numbers of your boiler. It then sends once more by itself.': 'De gegevens zijn verstuurd op {date}. De Hub wacht nog tot hij alle nummers van je ketel heeft uitgelezen. Daarna verstuurt hij vanzelf nog een keer.',
  'The Hub reads out your boiler by itself. You do not have to do anything.': 'De Hub leest je ketel zelf uit. Jij hoeft niets te doen.',
  'The Hub waits at most {n} more days for the readout.': 'De Hub wacht hoogstens nog {n} dagen op het uitlezen.',
  'The Hub waits at most 1 more day for the readout.': 'De Hub wacht hoogstens nog 1 dag op het uitlezen.',
  'In {n} days at the latest the Hub sends what it has read by then.': 'Uiterlijk over {n} dagen verstuurt de Hub wat hij dan heeft uitgelezen.',
  'Tomorrow at the latest the Hub sends what it has read by then.': 'Uiterlijk morgen verstuurt de Hub wat hij dan heeft uitgelezen.',
  'Today at the latest the Hub sends what it has read.': 'Uiterlijk vandaag verstuurt de Hub wat hij heeft uitgelezen.',
  'Your request to delete has not arrived yet. Tap \'Try sending again\'. After that you can share again.': 'Je verzoek om te wissen is nog niet aangekomen. Tik op \'Opnieuw proberen\'. Daarna kun je weer delen.',
  'There is nothing to delete: your Hub has not sent anything.': 'Er is niets om te wissen: je Hub heeft niets verstuurd.',
  'Reference:': 'Verwijzing:',
  'Write this code down. With it we can still delete for you later.': 'Schrijf deze code op. Daarmee kunnen wij later nog voor je wissen.',
  'The Hub could not store your request. Sharing is off. Try deleting again.': 'De Hub kon je verzoek niet bewaren. Het delen staat wel uit. Probeer het wissen opnieuw.',
  'Cancel': 'Annuleren',
  'Choose your boiler': 'Kies je ketel',
  'Save choice': 'Keuze bewaren',
  'Your choice was saved.': 'Je keuze is bewaard.',
  'Your boiler: {name}': 'Je ketel: {name}',
  'Other EMS boiler': 'Andere EMS-ketel',
  'Other EMS+ boiler': 'Andere EMS+-ketel',
  'Other OpenTherm boiler': 'Andere OpenTherm-ketel',
  'not chosen yet': 'nog niet gekozen',
  'The type of your boiler goes with the data as its name.': 'Het type van je ketel gaat als naam mee met de gegevens.',
  'You choose your boiler on the Hub.': 'Je kiest je ketel op de Hub.',
  'Without a type no name is sent, but the boiler product number and version are. So are brand numbers and, if recognised, our list number, so we usually know the boiler.': 'Zonder type gaat er geen naam mee, wel het productnummer en de versie van je ketel. Ook merknummers en bij herkenning ons lijstnummer: zo zien wij meestal welke ketel het is.',
  'This type is no longer in the list.': 'Dit type staat niet meer in de lijst.',
  'Your boiler type could not be read.': 'Het type van je ketel kon niet worden gelezen.',
  'That is why no name is sent, but the boiler product number and version are. So are brand numbers and, if recognised, our list number, so we usually know the boiler.': 'Daarom gaat er geen naam mee, wel het productnummer en de versie van je ketel. Ook merknummers en bij herkenning ons lijstnummer: zo zien wij meestal welke ketel het is.',
  'Without a chosen boiler the Hub sends what it hears from the boiler itself, without a name you chose.': 'Zonder gekozen ketel stuurt de Hub wat hij zelf van de ketel hoort, zonder de naam die jij koos.',
  'Open the Hub': 'Open de Hub',
 }};
const ERRORS = {};
const OTHER = /^[A-Za-z0-9 \-/.]{1,40}$/;
// The Hub keeps the brand and the model as the words sent: at most 40 characters of letters, digits, space, - / and . (else invalid_pick). A list entry with
// other characters (a few Buderus names carry an asterisk) goes as the same words with a space in their place.
const sendable = text => String(text).replace(/[^A-Za-z0-9 \-/.]/g, ' ').replace(/ +/g, ' ').trim().slice(0, 40).trim();
const REFRESH_MS = 30000;
// 1.4.12 (D1): the words of the three "other" boilers, as the card "Your boiler" under Heating says them.
const OTHER_BOILER = {ems: 'Other EMS boiler', ems_plus: 'Other EMS+ boiler', opentherm: 'Other OpenTherm boiler'};
const STYLE = `.sh{display:grid;gap:var(--ot-s2)}.sh p{margin:0;overflow-wrap:anywhere}.sh-head{display:flex;align-items:center;justify-content:space-between;gap:var(--ot-s3)}
.sh-rows{margin:0;padding:0;list-style:none;border:1px solid var(--ot-divider);border-radius:var(--ot-radius-s)}
.sh-rows li{display:flex;justify-content:space-between;align-items:flex-start;gap:var(--ot-s3);padding:var(--ot-s3);border-top:1px solid var(--ot-divider)}.sh-rows li:first-child{border-top:0}
.sh-label{min-width:0;font-weight:500}.sh-sub{display:block;margin-top:2px;font-weight:400;font-size:var(--ot-text-s);color:var(--ot-muted)}
.sh-val{flex:none;display:inline-flex;align-items:center;gap:6px;white-space:nowrap}.sh-dot{width:8px;height:8px;border-radius:50%;background:var(--ot-tone-ink,var(--ot-muted))}
.sh-quiet{color:var(--ot-muted)}.sh-ref{display:block;font-family:ui-monospace,Consolas,monospace;overflow-wrap:anywhere;user-select:all;color:var(--ot-fg)}
.sh-pick{display:grid;gap:var(--ot-s2)}.sh-short-title{margin:0;font-size:inherit;font-weight:500}.sh-short{margin:var(--ot-s2) 0 var(--ot-s3);padding-left:var(--ot-s4)}.sh-fold dl{margin:0;display:grid;gap:var(--ot-s2)}.sh-fold dt{font-weight:500}.sh-fold dd{margin:2px 0 0;color:var(--ot-fg-2)}
.sh-actions{display:flex;flex-wrap:wrap;gap:var(--ot-s2);align-items:center}.sh .btn{max-width:100%;white-space:normal;text-align:left}.sh-link{justify-self:start;height:auto}
@media(max-width:420px){.sh-actions .btn{flex:1 1 auto}}`;

// What the section shares with this part comes in once, when the section registers.
const build = ({notice}) => {
 // Per installation: the last answer, the pick being made, whether the permission is being sent. It outlives a redraw of the page.
 const memos = new Map();
 const memoOf = ctx => {
  if (!memos.has(ctx.entry_id)) memos.set(ctx.entry_id, {view: null, pick: null, picked: '', timer: null, working: false, error: '', saved: false, declined: false, foldOpen: false, sentOpen: false, detailsOpen: false, confirming: false});
  return memos.get(ctx.entry_id);
 };
 const dateOf = (ctx, seconds) => (Number.isFinite(seconds) && seconds > 0 ? new Date(seconds * 1000).toLocaleDateString(ctx.hass?.locale?.language || ctx.lang || 'en', {day: 'numeric', month: 'long', year: 'numeric'}) : '');
 const daysSentence = (t, n, ot) => ot ? (n > 1 ? t('In {n} days at the latest the Hub sends what it has read by then.', {n}) : n === 1
  ? t('Tomorrow at the latest the Hub sends what it has read by then.') : t('Today at the latest the Hub sends what it has read.'))
  : t('The Hub waits for one half hour with both: heating and hot water.') + ' ' + (n > 1 ? t('If none comes, in {n} days it sends what it has, if usable.', {n}) : n === 1
  ? t('If none comes, tomorrow it sends what it has, if usable.') : t('If none comes, today it sends what it has, if usable.'));

 // The rows and sentences of a Hub that shares. Every sentence is true for the state it is shown in: with configured false nothing leaves the house,
 // so nothing says that something is sent, waits to be sent or was sent.
 function status(ctx, doc, h, readout) {
  const {t} = ctx, waits = Array.isArray(doc.waiting_for) ? doc.waiting_for : [], seen = doc.seen || {}, sending = doc.configured === true;
  const pick = doc.boiler.pick || {};
  const chose = pick.other || (pick.brand && pick.model ? pick.brand + ' ' + pick.model : '');
  const row = (label, tone, value, sub) => h('li', null, h('span', {class: 'sh-label'}, label, sub ? h('span', {class: 'sh-sub', text: sub}) : null),
   h('span', {class: 'sh-val', 'data-tone': tone}, h('span', {class: 'sh-dot'}), value));
  const gone = name => !waits.includes(name);
  const identity = seen.identity === true && gone('identity'), heat = seen.heating_s > 0 && gone('heating'), water = seen.hot_water_s > 0 && gone('hot_water');
  // S1 (pakket 13): an OpenTherm Hub reads out the boiler's numbers (waiting_for "scan"; K5: "scan_stopped") and records no half hour: the panel says
  // what the Hub's own page says (data/html/boiler-share.js status()), row for row and sentence for sentence
  // 1.4.11 (D3a): `readout` is what the Hub says of the round (settings_share.readout_of: running, auto, never, unavailable, stopped, or nothing when it could not be read);
  // "happens by itself" is said only for a round that runs or starts by itself, as on the Hub's page.
  const ot = doc.link === 'opentherm', scanStopped = waits.includes('scan_stopped') || readout === 'stopped', scanned = gone('scan') && !scanStopped;
  const byItself = !scanStopped && (readout === 'running' || readout === 'auto');
  const state = sending ? doc.state : 'collecting', date = dateOf(ctx, doc.sent_at), tried = doc.last_try ? dateOf(ctx, doc.last_try.at) : '';
  // H5 (pakket 13): the key of this software expired; nothing is recorded or sent until an update, so only the one row says so
  // D5 (pakket E, 1.4.11): once the data went (sent, not accepted, given up) the Hub no longer knows what it saw before, so the rows to tick are not drawn at all;
  // the state, the row "Sending" and the sentence stay. D3: an OpenTherm boiler has one row, its numbers; "Brand and type" is an EMS row (the Hub calls an
  // OpenTherm boiler known with the maker's number alone, so "Read" would not be true there).
  const after = state === 'sent' || state === 'refused' || state === 'given_up';
  const rows = state === 'expired' || after ? [] : [
   ...(ot ? [] : [row(t('Brand and type'), identity ? 'ok' : 'accent', identity ? t('Read') : t('Waiting'),
    chose ? t('You chose: {boiler}', {boiler: chose}) : (identity ? null : t('Not read yet. The Hub reads them as soon as the boiler passes them on.')))]),
   ...(ot ? [row(t('The boiler\'s numbers'), scanned ? 'ok' : 'accent', scanned ? t('Read out') : readout === 'running' ? t('Reading the boiler') : t('Not read out yet'),
    scanned ? null : scanStopped ? t('Reading the boiler has stopped and does not start again by itself. Start it again with \'Read everything\' on the Hub under Diagnostics → All boiler data. After that the Hub sends the result by itself.')
     : byItself ? t('The Hub waits until it has read out all the numbers of your boiler. This takes 20 to 35 minutes and happens by itself.')
     : readout === 'never' ? t('The Hub has not read out your boiler yet and does not start by itself. Start it with \'Read everything\' on the Hub under Diagnostics → All boiler data. After that the Hub sends the result by itself.')
     : readout === 'unavailable' ? t('The Hub has no memory free to read out your boiler. The heating works as usual.') : null)] : [
   row(t('The boiler heats'), heat ? 'ok' : 'accent', heat ? t('Seen') : t('Waiting'), heat ? null : t('Not seen yet. This comes by itself as soon as the boiler heats.')),
   row(t('The boiler makes hot water'), water ? 'ok' : 'accent', water ? t('Seen') : t('Waiting'), water ? null : t('Not seen yet. This comes by itself as soon as someone uses hot water.'))])];
  const again = sending && state === 'collecting' && Number.isFinite(doc.sent_at);
  rows.push(!sending ? row(t('Sending boiler data'), 'rest', t('Not sent yet'), t('This version of the Hub does not send anything yet.'))
   : state === 'sent' ? row(t('Sending boiler data'), 'ok', t('Sent'), date ? t('Sent on {date}.', {date}) : null)
   : state === 'sending' ? row(t('Sending boiler data'), 'accent', t('Busy'), t('The Hub is sending the data now.'))
   : state === 'refused' ? row(t('Sending boiler data'), 'error', t('Not accepted'), tried ? t('Emthera did not accept the data of {date}.', {date: tried}) : t('Emthera did not accept the data.'))
   : state === 'given_up' ? row(t('Sending boiler data'), 'error', t('Given up'), t('The Hub gave up sending the data.'))
   : state === 'expired' ? row(t('Sending boiler data'), 'rest', t('Stopped'), t('This version of the Hub software can no longer share. After an update it can again; the heating does not notice it.'))
   : again ? row(t('Sending boiler data'), 'ok', t('Sent'), ot ? t('Sent on {date}. The Hub is waiting until it has read out all the numbers of your boiler.', {date}) : t('Sent on {date}. The Hub is waiting for better measurements.', {date}))
   : state === 'ready' ? row(t('Sending boiler data'), 'accent', t('Soon'), ot ? t('The Hub has read out your boiler and sends it by itself.') : t('The Hub has enough measurements and sends them by itself.'))
   : row(t('Sending boiler data'), 'rest', t('Not sent yet'), ot ? t('This starts by itself once the Hub has read out the numbers of your boiler.') : t('This starts by itself as soon as everything has been seen.')));
  const lines = [];
  if (!sending) lines.push(notice(ctx, t('This version of the Hub does not send anything yet.') + ' ' + t('Nothing leaves your home.'), 'warning'));
  else if (state === 'collecting' || state === 'ready') {
   if (state === 'collecting' && again) lines.push(h('p', {class: 'sh-quiet', 'data-part': 'share-again', text: ot ? t('The data was sent on {date}. The Hub still waits until it has read out all the numbers of your boiler. It then sends once more by itself.', {date})
    : t('The data was sent on {date}. The Hub still waits for one half hour with both: heating and hot water. It then sends once more by itself.', {date})}));
   else if (state === 'collecting' && (ot ? byItself : true)) lines.push(h('p', {class: 'sh-quiet', text: ot ? t('The Hub reads out your boiler by itself. You do not have to do anything.') : t('The Hub records by itself. You do not have to do anything. This can take a few days.')}));
   if (state === 'collecting' && Number.isInteger(doc.days_left)) lines.push(h('p', {class: 'sh-quiet', text: again ? (ot ? (doc.days_left > 1 ? t('The Hub waits at most {n} more days for the readout.', {n: doc.days_left}) : t('The Hub waits at most 1 more day for the readout.'))
    : doc.days_left > 1 ? t('The Hub waits at most {n} more days for better measurements.', {n: doc.days_left}) : t('The Hub waits at most 1 more day for better measurements.')) : daysSentence(t, doc.days_left, ot)}));
   if (!ot && waits.includes('length')) lines.push(h('p', {class: 'sh-quiet', text: t('The Hub has not recorded a full half hour yet.')}));
   if (waits.includes('network')) lines.push(h('p', {class: 'sh-quiet', text: t('The Hub could not send the data yet. It will try again later.')}));
   const last = doc.last_try && doc.last_try.result === 'try_later' ? doc.last_try : null;
   if (last) lines.push(h('p', {class: 'sh-quiet', text: Number.isFinite(last.at) ? t('Sending did not work on {date}. The Hub tries again later.', {date: dateOf(ctx, last.at)}) : t('Sending did not work. The Hub tries again later.')}));
  } else if (state === 'sent') lines.push(h('p', {class: 'sh-quiet', text: t('Thank you. You do not have to do anything more.')}));
  else if (state === 'refused') lines.push(h('p', {class: 'sh-quiet', text: t('There is nothing you can do about this yourself. If you want us to look into it, send us the reference below.')}));
  else if (state === 'given_up') lines.push(h('p', {class: 'sh-quiet', text: t('There is nothing you can do about this yourself.')}));
  if (sending) lines.push(notice(ctx, t('With this data Emthera can see what your boiler can do.'), 'info'));
  return {rows: h('ul', {class: 'sh-rows', 'data-part': 'share-rows'}, rows), lines};
 }

 // D1: on a Hub that says the boiler choice (view.choice) the block asks nothing about the boiler: one line says which boiler goes along, and where
 // there is no type, one sentence and a button say where it is chosen (the Hub; the address is only asked for when the button is tapped).
 // D2: on OpenTherm nothing is asked and no pick is sent, whatever the Hub is.
 function choiceLine(ctx, choice, ot) {
  const {kit, t} = ctx, {h} = kit;
  const name = choice.name || (choice.other ? t(OTHER_BOILER[choice.other]) : t('not chosen yet'));   // the words of the Hub: "Your boiler: not chosen yet"
  const parts = [h('p', {'data-part': 'share-boiler', text: t('Your boiler: {name}', {name})})];
  const say = (part, ...texts) => parts.push(h('p', {class: 'sh-quiet', 'data-part': part, text: texts.join(' ')}));
  if (ot && !choice.name && !choice.other) say('share-boiler-none', t('Without a chosen boiler the Hub sends what it hears from the boiler itself, without a name you chose.'));   // B1: sharing works without a chosen boiler
  // AA1, AA14: no type, whether a row was chosen or nothing: no name goes, and what goes all the same; the same words as the Hub's page
  if (!ot && !choice.type && !choice.no_name) say('share-boiler-no-type', t('Without a type no name is sent, but the boiler product number and version are. So are brand numbers and, if recognised, our list number, so we usually know the boiler.'));
  // AA7: a saved type whose name does not go (settings_share.py, no_name): an older one, or one this list cannot read. A "twin" is called exactly like a type of the list: its name stands above, nothing is said (C4).
  if (choice.no_name === 'old' || choice.no_name === 'unread') say('share-boiler-no-name', choice.no_name === 'old' ? t('This type is no longer in the list.') : t('Your boiler type could not be read.'), t('That is why no name is sent, but the boiler product number and version are. So are brand numbers and, if recognised, our list number, so we usually know the boiler.'));
  if (choice.type && !choice.no_name) say('share-boiler-type', t('The type of your boiler goes with the data as its name.'));
  if (!choice.type && !(ot && choice.name)) {
   const said = h('div', {'data-part': 'share-boiler-said'});
   const go = kit.button(t('Open the Hub'), async () => {
    go.disabled = true; said.replaceChildren();
    try { const answer = await ctx.action('boiler_choice_page', {}); if (answer?.url) window.open(answer.url, '_blank', 'noopener'); }
    catch (err) { said.replaceChildren(kit.inlineError(err?.text || ctx.errorText(err?.code || 'unknown'))); }
    go.disabled = false;
   }, 'outlined', {'data-action': 'share-boiler-hub'});
   parts.push(h('p', {class: 'sh-quiet', text: t('You choose your boiler on the Hub.')}), ctx.readOnly ? null : go, said);
  }
  return h('div', {class: 'sh-boiler', 'data-part': 'share-boiler-choice'}, ...parts.filter(Boolean));
 }

 // The pick: brand, then type, from the catalogue the model carries; or a boiler that is not in the list, with a free text of at most 40 characters.
 function pickBox(ctx, m, view, redraw) {
  const {t, kit} = ctx, {h} = kit, stored = view.doc.boiler.pick || {}, boilers = view.boilers || [];
  const key = JSON.stringify(stored);
  if (!m.pick || m.picked !== key) { m.picked = key; m.pick = {brand: stored.brand || '', model: stored.model || '', other: stored.other || '', useOther: !!stored.other || boilers.length === 0, error: ''}; }
  const p = m.pick, types = (boilers.find(b => b.brand === p.brand) || {types: []}).types;
  const error = h('p', {class: 'error', role: 'alert', 'data-share-error': '', hidden: !p.error, text: p.error});
  const parts = [];
  if (!p.useOther) {
   parts.push(kit.fields.select({key: 'share-brand', hass: ctx.hass, label: t('Boiler brand'), value: p.brand, disabled: ctx.readOnly,
    options: [{value: '', label: t('Choose a brand')}, ...boilers.map(b => ({value: b.brand, label: b.brand}))], onChange: v => { p.brand = v; p.model = ''; p.error = ''; redraw(); }}).el,
    kit.fields.select({key: 'share-type', hass: ctx.hass, label: t('Boiler type'), value: types.find(x => x === p.model || sendable(x) === p.model) || '', disabled: ctx.readOnly || !p.brand,
     options: [{value: '', label: t('Choose a type')}, ...types.map(x => ({value: x, label: x}))], onChange: v => { p.model = v; p.error = ''; }}).el);
  } else {
   parts.push(kit.fields.text({key: 'share-other', hass: ctx.hass, label: t('Brand and type of your boiler'), value: p.other, maxlength: 40, disabled: ctx.readOnly,
    help: t('Use at most 40 characters: letters, digits, spaces and - / .'), onChange: v => { p.other = v; p.error = ''; }}).el,
    h('p', {class: 'sh-quiet', 'data-part': 'share-other-stays', text: t('What you type here stays on the Hub: it is not sent.')}));   // N5: what is typed here never leaves the house
  }
  if (boilers.length && !ctx.readOnly) parts.push(kit.button(p.useOther ? t('Choose from the list instead') : t('My boiler is not in the list'), () => { p.useOther = !p.useOther; p.error = ''; redraw(); }, 'text', {'data-action': 'share-other-toggle', class: 'btn text sh-link'}));
  parts.push(error);
  // true when nothing is wrong (sent, or unchanged); false when the person has to look (the reason is shown)
  const body = () => (p.useOther ? (p.other.trim() ? {other: p.other.trim()} : {}) : (p.brand && p.model ? {brand: sendable(p.brand), model: sendable(p.model)} : {}));
  const same = b => (b.other || null) === (stored.other || null) && (b.brand || null) === (stored.brand || null) && (b.model || null) === (stored.model || null);
  // what is wrong in the panel itself, said in words, before anything is sent
  const check = () => {
   if (!p.useOther && p.brand && !p.model) { p.error = t('Choose the type of your boiler too, or leave the brand empty.'); redraw(); return false; }
   if (p.useOther && p.other.trim() && !OTHER.test(p.other.trim())) { p.error = t('Use at most 40 characters: letters, digits, spaces and - / .'); redraw(); return false; }
   return true;
  };
  const commit = async () => {
   if (!check()) return false;
   const b = body();
   if (same(b)) return true;
   try {
    const answer = await ctx.action('share_pick', {...b, language: ctx.lang});
    m.view = answer?.share || null; m.pick = null; m.answeredAt = Date.now();
    return true;
   } catch (e) { p.error = e?.code === 'e32_no_own_password' ? e.text : e?.code === 'share_busy' ? t('The Hub is busy. Try again in a moment.') : e?.code === 'share_permission_off' ? t('Sharing is off. Switch it on to share the name of your boiler.') : t('The Hub did not accept this choice.'); redraw(); return false; }
  };
  return {el: h('div', {class: 'sh-pick', 'data-part': 'share-pick'}, ...parts), commit};
 }

 // "Delete what I shared" (AUTO-4B): the sentence of the Hub's `forget` member, the button (or "Try sending again"), and the question in the panel itself.
 function forgetParts(ctx, m, doc, send, paint) {
  const {kit, t} = ctx, {h} = kit, f = doc.forget && typeof doc.forget === 'object' ? doc.forget : null, state = f ? f.state : null;
  const say = (part, text) => h('p', {class: 'sh-quiet', 'data-part': part, text}), status = [];
  // What happens to the data, the same words before and after the request.
  const whatGoes = () => [t('Our server deletes your daily reports and what waits once your request arrives. Our computer follows later, sometimes by hand.'),
   t('A line with the date and check numbers stays, with no end date. Those numbers are worked out from your codes.')];
  if (state === 'waiting') {
   status.push(say('share-forget-state', doc.configured === true ? t('Your request to delete is ready. The Hub sends it by itself.') : t('This version of the Hub does not send anything yet. Your request stays.')));
   if (doc.configured === true && f.last_try && f.last_try.result === 'try_later') status.push(say('share-forget-later', Number.isFinite(f.last_try.at) ? t('Sending did not work on {date}. The Hub tries again later.', {date: dateOf(ctx, f.last_try.at)}) : t('Sending did not work. The Hub tries again later.')));
  } else if (state === 'sending') status.push(say('share-forget-state', t('The Hub is sending your request now.')));
  else if (state === 'sent') {
   const at = [f.sent_at, f.last_try && f.last_try.at, f.asked_at].find(x => Number.isFinite(x) && x > 0);   // 0 is "unknown" (no clock yet): never a date
   status.push(say('share-forget-state', Number.isFinite(at) ? t('Your request to delete was sent on {date}.', {date: dateOf(ctx, at)}) : t('Your request to delete was sent.')));
   whatGoes().forEach(text => status.push(say('share-forget-goes', text)));
  } else if (state === 'refused') status.push(say('share-forget-state', t('Your request to delete has not arrived yet. Tap \'Try sending again\'. After that you can share again.')));
  else if (state === 'given_up') status.push(say('share-forget-state', t('Your request to delete has not arrived yet. Tap \'Try sending again\'. After that you can share again.')));
  const buttons = [], pending = state === 'waiting' || state === 'sending';
  if (state === 'refused' || state === 'given_up') buttons.push(kit.button(t('Try sending again'), () => send('share_forget', {}), 'outlined', {'data-action': 'share-forget-again', disabled: m.working}));
  else if (doc.reference && !f && (doc.sent_at !== null && doc.sent_at !== undefined || doc.state === 'sending' || doc.permission.on === false || doc.days_sent === true)) buttons.push(kit.button(t('Delete what I shared'), () => { m.confirming = true; m.error = ''; paint(); }, 'outlined', {'data-action': 'share-forget', disabled: m.working}));
  // R2b, as on the Hub's own page (boiler-share.js maybeArrived): something left the house and nobody knows whether it arrived
  const s = doc.state, waits = (s === 'collecting' || s === 'ready') && !Number.isFinite(doc.sent_at) && !!doc.last_try && doc.last_try.result === 'try_later';
  const maybe = doc.configured === true && doc.reference && !f && doc.days_sent === true && (waits || s === 'refused' || s === 'given_up')
   ? say('share-maybe', t('Something may have arrived already. You can have it deleted here.')) : null;
  const confirm = [notice(ctx, [...whatGoes(), t('Sharing is also switched off.')].join(' '), 'warning'),
   h('div', {class: 'sh-actions'}, kit.button(t('Yes, delete'), async () => { m.confirming = false; await send('share_forget', {}); }, 'filled', {'data-action': 'share-forget-yes', disabled: m.working}),
    kit.button(t('Cancel'), () => { m.confirming = false; paint(); }, 'outlined', {'data-action': 'share-forget-cancel'}))];
  // The Hub refuses the question (409 forget_not_arrived) while the request to delete was not accepted or given up: then it is not offered either.
  return {status, buttons, maybe, confirm, pending, undelivered: state === 'refused' || state === 'given_up'};
 }

 // The block. `host` is its card; it stays out of the page (hidden, empty) until the Hub answers with a document.
 function shareCard(ctx) {
  // The actions are the administrator's (settings/action): a reader's panel never asks, so it shows no block and makes no request.
  if (ctx.readOnly) return null;
  const {kit, t} = ctx, {h} = kit, m = memoOf(ctx);
  const host = h('section', {class: 'ot-card form sh', 'data-group': 'share', hidden: true});
   const set = (view, unreadable = false) => { m.view = view; m.unreadable = !view && unreadable; paint(); };
  const send = async (name, values) => {
   m.working = true; m.error = ''; paint();
   try { const answer = await ctx.action(name, {...values, language: ctx.lang}); m.view = answer?.share || null; m.answeredAt = Date.now(); return true; }
   catch (e) {
    m.error = e?.code === 'e32_no_own_password' ? e.text : e?.code === 'share_not_supported' ? t('This boiler connection cannot share data yet.') : e?.code === 'share_busy' ? t('The Hub is busy. Try again in a moment.')
     : e?.code === 'share_nothing_sent' ? t('There is nothing to delete: your Hub has not sent anything.')
     : e?.code === 'share_forget_pending' ? t('Your request to delete has not been sent yet. After that you can switch sharing on again.')
     : e?.code === 'share_forget_not_arrived' ? t('Your request to delete has not arrived yet. Tap \'Try sending again\'. After that you can share again.') : t('The Hub could not save this. Try again.');
    if (name === 'share_forget' && e?.code === 'share_no_storage') m.error = t('The Hub could not store your request. Sharing is off. Try deleting again.');
    if (name === 'share_forget') {
     // whatever the answer was the Hub may have changed (a 503 has switched sharing off already): read what it says and draw that
     try { const again = await ctx.action('share_state', {language: ctx.lang}); m.view = again?.share || m.view; m.answeredAt = Date.now(); } catch (_) { /* the next look does it */ }
    }
    return false;
   }
   finally { m.working = false; paint(); }
  };
  function paint() {
   const view = m.view;
   // D4a (1.4.11): a Hub that has the routes but whose answer cannot be read says so in one line, as the Hub's own page does, instead of nothing.
   if ((!view || !view.doc) && m.unreadable) {
    host.hidden = false;
    host.replaceChildren(h('style', {text: STYLE}), h('header', {class: 'ot-card-head'}, h('div', {class: 'ot-card-titles'}, h('h3', {class: 'ot-card-title', text: t('Share data with Emthera')}))),
     h('p', {class: 'sh-quiet', 'data-part': 'share-unreadable', role: 'status', text: t('The data about sharing cannot be read right now.')}));
    return;
   }
   if (!view || !view.doc) { host.hidden = true; host.replaceChildren(); return; }
   host.hidden = false;
   const doc = view.doc, on = doc.permission.on === true, words = view.text || {};
   const kids = [h('style', {text: STYLE}), h('header', {class: 'ot-card-head'}, h('div', {class: 'ot-card-titles'}, h('h3', {class: 'ot-card-title', text: t('Share data with Emthera')}))),
    h('div', {class: 'sh-head'}, kit.chip(on ? t('Sharing on') : t('Sharing off'), on ? 'ok' : 'rest'))];
   // The boiler is asked for only on an older Hub that does not say its choice (1.4.10, 1.4.11), while it shares, and not on OpenTherm (D1, D2, D3). A Hub that
   // knows this text says its choice itself: until that message is here nothing is asked (AA8: text 7 says nothing of "my boiler is not in the list").
   const ot = doc.link === 'opentherm', choice = view.choice && typeof view.choice === 'object' ? view.choice : null, asks = on && !ot && !choice && view.old_hub === true;
   const pick = asks ? pickBox(ctx, m, view, paint) : null;
   // X1: the reference is there while the Hub holds one, sharing on or off: it is what a person names to have his data deleted when the button no longer works.
   const reference = doc.reference ? h('p', {class: 'sh-quiet', 'data-part': 'share-reference'}, t('Reference:') + ' ', h('span', {class: 'sh-ref', text: doc.reference}), doc.forget?.state === 'sent' ? null : h('span', {'data-part': 'share-reference-why', text: t('Write this code down. With it we can still delete for you later.')})) : null;
   const problem = m.error ? notice(ctx, m.error, 'error') : null;
   const forget = forgetParts(ctx, m, doc, send, paint);
   if (on) {
    const s = status(ctx, doc, h, view.readout || undefined);
    // C10: the rows are about the boiler's data only; a Hub that sends day reports (from 1.4.10) says days_sent
    const daily = doc.configured === true && doc.expired !== true && doc.state !== 'expired' && typeof doc.days_sent === 'boolean';
    kids.push(s.rows, daily ? h('p', {class: 'sh-quiet', 'data-part': 'share-daily', text: t('The Hub sends a daily report every night.')}) : null, ...s.lines, reference);
    if (asks) kids.push(kit.fold({key: 'share-pick', title: doc.boiler.recognised === true ? t('Choose your boiler yourself') : t('Choose your boiler'), icon: 'info', open: m.foldOpen || doc.boiler.recognised !== true || !!(doc.boiler.pick && (doc.boiler.pick.other || doc.boiler.pick.brand)),
     onToggle: o => { m.foldOpen = o; }, data: {section: 'share-pick'}}, pick.el,
     ctx.readOnly ? null : h('div', {class: 'sh-actions'}, kit.button(t('Save choice'), async () => { if (await pick.commit()) { m.saved = true; paint(); setTimeout(() => { m.saved = false; paint(); }, 4000); } }, 'outlined', {'data-action': 'share-save-pick'})),
     m.saved ? h('p', {class: 'sh-quiet', role: 'status', text: t('Your choice was saved.')}) : null));
    kids.push(problem);
    kids.push(...forget.status);
    if (m.confirming) kids.push(...forget.confirm);
    else kids.push(forget.maybe, h('div', {class: 'sh-actions'}, kit.button(words.off, () => send('share_permission', {on: false}), 'outlined', {'data-action': 'share-off', disabled: m.working}), ...forget.buttons));
   } else {
    // T7: a Hub with older software refuses a yes to this text: no question and nothing that belongs to it
    const oldHub = view.old_hub === true;
    if (!forget.undelivered) kids.push(h('p', {class: 'sh-quiet', text: m.declined ? t('You do not share anything. You can switch this on whenever you like.') : forget.pending ? t('The Hub no longer records anything.') : t('The Hub records nothing and sends nothing.')}));
    kids.push(...forget.status, reference);
    // N2: the key of this software expired: the one line stays with sharing off as well (a request to delete still goes)
    if (doc.expired === true) kids.push(h('p', {class: 'sh-quiet', 'data-part': 'share-expired', text: t('This version of the Hub software can no longer share. After an update it can again; the heating does not notice it.')}));
    if (m.confirming) kids.push(...forget.confirm);
    else if (forget.buttons.length) kids.push(h('div', {class: 'sh-actions'}, ...forget.buttons));
    // While the request to delete is on its way, or did not arrive, or the key of this software expired, the question is not offered (the Hub would
    // refuse it): one sentence (for an undelivered request: the state's own) and, where there is one, the button that works take its place.
    if (forget.pending || forget.undelivered || doc.expired === true) {
     if (forget.pending) kids.push(h('p', {class: 'sh-quiet', 'data-part': 'share-forget-pending', text: t('Once it has been sent, you can switch sharing on again.')}));
     kids.push(problem);
     host.replaceChildren(...kids.filter(Boolean));
     return;
    }
    if (oldHub) {
     kids.push(h('p', {'data-part': 'share-old-hub', text: t('Your Hub still has older software. Update it first. Then you can say yes here.')}), problem);
     host.replaceChildren(...kids.filter(Boolean));
     return;
    }
    // W5: only who said yes to an older text (GET /share agreed_text: the number of the last text that got a yes, 0 never) reads that it was wrong; the words are the file's.
    const lastYes = Number(doc.agreed_text);
    const oldText = lastYes >= 1 && lastYes < view.version && words.again ? h('div', {'data-part': 'share-old-text'}, notice(ctx, words.again, 'info')) : null;
    kids.push(h('h4', {class: 'ot-card-title', text: words.title}), oldText, ...String(words.intro || '').split('\n\n').map(text => h('p', {text})));
    if (doc.configured !== true) kids.push(h('p', {class: 'sh-quiet', 'data-part': 'share-not-configured', text: t('This version of the Hub does not send anything yet: nothing leaves your home. Your choice is remembered.')}));
    // What and how long first; every paragraph word for word one tap further. The open state outlives a redraw of the card.
    const short = words.short || {title: '', lines: []};
    kids.push(kit.fold({key: 'share-sent', title: t('What is sent?'), icon: 'info', open: m.sentOpen, onToggle: o => { m.sentOpen = o; }, data: {section: 'share-sent'}},
     h('h5', {class: 'sh-short-title', text: short.title}), h('ul', {class: 'sh-short', 'data-part': 'share-short'}, short.lines.map(text => h('li', {text}))),
     kit.fold({key: 'share-details', title: words.details, icon: 'info', open: m.detailsOpen, onToggle: o => { m.detailsOpen = o; }, data: {section: 'share-details'}},
      h('dl', null, (words.paragraphs || []).flatMap(p => [h('dt', {text: p.title}), h('dd', {text: p.text})])))));
    kids.push(problem);
    if (choice) kids.push(choiceLine(ctx, choice, ot));
    if (!ctx.readOnly) kids.push(h('div', {class: 'sh-actions'},
     // The Hub keeps a pick only while the permission is on: settings_share.py sends the pick of the saved type after the yes (D5); from here goes the permission alone.
     kit.button(words.yes, async () => { m.declined = false; await send('share_permission', {on: true, text_version: view.version}); paint(); }, 'filled', {'data-action': 'share-yes', disabled: m.working}),
     kit.button(words.no, () => { m.declined = true; paint(); }, 'outlined', {'data-action': 'share-no'})));
   }
   host.replaceChildren(...kids.filter(Boolean));
  }
  // One look when the card is drawn, then every 30 s while it is on the page (and not while a control inside it is in use).
  // The card is made before the page puts it in: a look that comes first waits for it (a card that never comes in is given up after 10 s), and a newer draw of the
  // card takes the loop over, so there is never more than one.
  const mine = m.gen = (m.gen || 0) + 1;
  let waited = 0;
  const look = async () => {
   if (m.gen !== mine) return;
   if (!host.isConnected) { if (++waited < 100) m.timer = setTimeout(look, 100); return; }
   if (!m.working && !m.confirming && !host.contains(host.getRootNode().activeElement)) {
    try { const answer = await ctx.action('share_state', {language: ctx.lang}); if (m.gen === mine) { m.answeredAt = Date.now(); set(answer?.share || null, answer?.unreadable === true && !m.view); } }
    catch (e) { if (!m.view && m.gen === mine) set(null); }   // what was read stays; an action that fails by itself says nothing (only the Hub's own "cannot be read" does)
   }
   if (m.gen === mine) m.timer = setTimeout(look, REFRESH_MS);
  };
  paint();
  clearTimeout(m.timer);
  // a new draw looks at once only when there is no answer yet; else when 30 s since the last answer are over (a redraw that changes nothing asks the Hub nothing)
  m.timer = setTimeout(look, Number.isFinite(m.answeredAt) ? Math.max(0, REFRESH_MS - (Date.now() - m.answeredAt)) : 0);
  return host;
 }
 return {shareCard};
};

(window.OpenThermostatSettingsParts ||= {})["installation_share"] = {build, texts: TEXTS, errors: ERRORS};
window.dispatchEvent(new CustomEvent('openthermostat-settings-part', {detail: "installation_share"}));
