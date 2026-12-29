// Vorschau ohne Gerät: ersetzt die Verbindung zum ESP durch einen erfundenen Waschgang.
// 1 Sekunde entspricht 1 Minute. Fall wählen mit ?fall=laeuft|vorwahl|bereit|fertig|fehler|still|fremd|bosch|wahl|falsch|weg
// und die Startminute mit &minute=30.
(() => {
  const DAUER = 79, PHASEN = [[0, 1, 'Vorwäsche'], [9, 2, 'Waschen'], [48, 3, 'Spülen'], [67, 4, 'Schleudern']];
  const FAELLE = {laeuft: 'Läuft', vorwahl: 'Startzeitvorwahl', bereit: 'Bereit', fertig: 'Fertig', fehler: 'Fehler', still: 'Bus still', fremd: 'Gestört', bosch: 'Bosch/Siemens', wahl: 'Ohne Hersteller', falsch: 'Falscher Hersteller', weg: 'Offline'};
  let wahl = new URLSearchParams(location.search);
  let fall = FAELLE[wahl.get('fall')] ? wahl.get('fall') : 'laeuft', minute = +(wahl.get('minute') || 24), sek = 0, aktiv = null, gesendet = {}, malen = () => {};
  const zwei = n => n.toString(16).toUpperCase().padStart(2, '0');

  class DemoQuelle extends EventTarget {
    constructor() { super(); this.readyState = 0; aktiv = this; gesendet = {}; setTimeout(() => { if (aktiv !== this) return; this.readyState = 1; this.puls(); }, 60); }
    close() { this.readyState = 2; }
    melde(art, data) { this.dispatchEvent(new MessageEvent(art, {data: typeof data === 'string' ? data : JSON.stringify(data)})); }
    wert(domain, name, value, uom, n) {
      const state = value === null ? 'NA' : domain === 'binary_sensor' || domain === 'switch' ? (value ? 'ON' : 'OFF') : typeof value === 'number' ? value.toFixed(n || 0) + (uom ? ' ' + uom : '') : value;
      const id = domain + '/' + name, schl = JSON.stringify([value, state]);
      const messung = /je Minute|Signal/.test(name) && sek % 5 === 0;
      if (gesendet[id] === schl && !messung) return;
      gesendet[id] = schl;
      this.melde('state', {id, domain, name, value: value === null ? 'NaN' : value, state, uom});
    }
    rahmen(ziel, quelle, daten) {
      const b = [0xC9, ziel, quelle, daten.length, ...daten];
      b.push(b.reduce((a, x) => a ^ x, 0));
      this.melde('log', '\u001b[0;36m[D][macs:142]: ' + b.map(zwei).join(' ') + ' \u001b[0m');
    }
    dbus(ziel, a, b, ...daten) {
      const r = [daten.length + 2, ziel, a, b, ...daten];
      let crc = 0;
      for (const x of r) { crc ^= x << 8; for (let i = 0; i < 8; i++) crc = (crc & 0x8000 ? crc << 1 ^ 0x1021 : crc << 1) & 0xFFFF; }
      this.melde('log', '\u001b[0;36m[D][dbus:142]: ' + [...r, crc >> 8, crc & 255].map(zwei).join(' ') + ' \u001b[0m');
    }
    puls() {
      if (fall === 'weg') { this.readyState = 0; if (this.onerror) this.onerror(); return; }
      const s = (n, v, u, k) => this.wert('sensor', n, v, u, k), t = (n, v) => this.wert('text_sensor', n, v), b = (n, v) => this.wert('binary_sensor', n, v);
      if (sek % 10 === 0 || !gesendet.ping) { gesendet.ping = 1; this.melde('ping', {title: 'Waschmaschine', comment: 'XIAO ESP32-C5', ota: true, log: true, lang: 'de'}); }
      const bosch = fall === 'bosch', stumm = ['still', 'fremd', 'wahl', 'falsch'].includes(fall), lauf = (fall === 'laeuft' || bosch) && minute < DAUER, fertig = fall === 'fertig' || ((fall === 'laeuft' || bosch) && !lauf);
      const ph = PHASEN.filter(p => minute >= p[0]).pop(), rest = Math.max(0, DAUER - minute), vor = Math.max(1, 95 - Math.floor(sek / 6));
      b('Bus verbunden', !stumm);
      s('Bus gültige Nachrichten je Minute', stumm ? 0 : 58 + sek % 7); s('Bus Bytes je Minute', fall === 'still' ? 0 : stumm ? 412 : 690 + (sek * 13) % 60);
      s('WLAN-Signal', -52 - sek % 4, 'dBm'); s('Laufzeit', 93780 + Math.floor(sek / 60) * 60, 's'); s('Freier Arbeitsspeicher', 171, 'kB');
      t('Washery Version', '0.9.0'); t('ESPHome Version', '2026.12.2'); t('IP-Adresse', '192.0.2.10'); t('WLAN', 'Beispielnetz');
      this.wert('button', 'Neustart', ''); this.wert('button', 'Safe Mode', ''); this.wert('button', 'Web-Passwort zurücksetzen', ''); this.wert('button', 'Jetzt starten', '');
      t('Fernstart', 'Bereit'); t('Gerätestatus', 'OK'); t('Letzter Neustart', 'Strom eingeschaltet'); this.wert('text', 'Web-Passwort', ''); this.wert('text', 'Programmnamen', namen); this.wert('switch', 'Bluetooth-Proxy', proxy, '');
      this.wert('select', 'Busprotokoll', bosch ? 'Bosch/Siemens (D-Bus)' : fall === 'wahl' ? 'Noch nicht gewählt' : 'AEG/Electrolux (MACS)');
      t('Buserkennung', {still: 'Warte auf Daten', fremd: 'Nichts Lesbares', wahl: 'Nicht gewählt, erkannt: AEG/Electrolux (MACS)', falsch: 'Passt nicht, erkannt: Bosch/Siemens (D-Bus)'}[fall] || 'Passt');
      if (stumm) return;
      t('Zustand', lauf ? 'Läuft' : fertig ? 'Fertig' : fall === 'vorwahl' ? 'Startzeitvorwahl' : fall === 'fehler' ? 'Fehler' : 'Bereit');
      t('Phase', lauf ? ph[2] : '-');
      s('Restzeit', lauf ? rest : fertig ? 0 : DAUER, 'min'); s('Fortschritt', lauf ? Math.round(minute / DAUER * 100) : fertig ? 100 : null, '%');
      s('Start in', fall === 'vorwahl' ? vor : null, 'min');
      s('Programmnummer', 2); t('Programm', 'Pflegeleicht'); s('Temperatur eingestellt', 40, '°C'); s('Schleuderdrehzahl eingestellt', 1200, 'U/min');
      b('Tür', false); b('Tür verriegelt', lauf || fall === 'fehler');
      b('Vorwäsche', true); b('Flecken', false); b('Extra Spülen', true); b('Leichtbügeln', false); b('Soft Plus', false);
      if (bosch) {
        for (const n of ['Fehlercode', 'Letzter Fehlercode']) t(n, '');
        for (const n of ['Betriebsstunden', 'Waschgänge']) s(n, null);
        if (sek % 3 === 0) this.dbus(0x21, 0x10, 0x02, rest * 60 >> 8, rest * 60 & 255);
        if (sek % 6 === 1) this.dbus(0x21, 0x10, 0x03, [5, 5, 11, 26][ph[1] - 1]);
        if (sek % 6 === 4) this.dbus(0x11, 0x10, 0x06, 2, 120, 3, 1, 0, 0x80, 0, 0);
        return;
      }
      t('Fehlercode', fall === 'fehler' ? 'E20' : 'Keiner'); t('Letzter Fehlercode', fall === 'fehler' ? 'E20' : 'E10');
      s('Betriebsstunden', 1312.4, 'h', 1); s('Waschgänge', 846);
      if (sek % 3 === 0) this.rahmen(0x2A, 0x21, [0x52, 0, lauf ? 2 : fertig ? 3 : fall === 'vorwahl' ? 8 : fall === 'fehler' ? 9 : 1, lauf ? ph[1] : 0, 0, lauf ? 0x10 : 0, 0, 0, 0, 0]);
      if (sek % 3 === 1) this.rahmen(0x2A, 0x21, [0x56, 3, 0, 0, rest]);
      if (sek % 6 === 2) this.rahmen(0x21, 0x2A, [0x50, 3, 40, 24, 0, 0, 0x10, 0x80, 0, 0, 0, 0, 2, 0]);
    }
  }
  window.EventSource = DemoQuelle;
  let namen = '2=Pflegeleicht', proxy = false;
  window.fetch = async (u, o) => {
    const pfad = decodeURIComponent(String(u));
    if (pfad.startsWith('/text/Programmnamen')) namen = new URLSearchParams(o.body).get('value');
    if (pfad.startsWith('/switch/')) proxy = pfad.endsWith('turn_on');
    if (pfad.startsWith('/select/')) { fall = String(o.body).includes('D-Bus') ? 'bosch' : 'laeuft'; minute = 24; gesendet = {}; malen(); }
    if (pfad.startsWith('/button/Jetzt starten')) { fall = 'laeuft'; minute = 0; malen(); }
    return new Response(pfad === '/update' ? 'Update Successful!' : '', {status: 200});
  };
  // Eigene Ablage, damit die Vorschau keine echten Programmnamen ändert.
  const ablage = {};
  const speicher = {getItem: k => k in ablage ? ablage[k] : null, setItem: (k, v) => { ablage[k] = String(v); }, removeItem: k => { delete ablage[k]; }};
  try { Object.defineProperty(window, 'localStorage', {value: speicher, configurable: true}); } catch (e) {}
  setInterval(() => { sek++; if ((fall === 'laeuft' || fall === 'bosch') && minute < DAUER) minute++; if (aktiv && aktiv.readyState === 1) aktiv.puls(); }, 1000);

  if (wahl.get('leiste') === '0') return;
  const leiste = document.createElement('div');
  leiste.setAttribute('data-fest', '');
  leiste.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:7px;padding:10px 18px;background:#1d2b2b;border-bottom:1px solid rgba(255,255,255,.14);font-size:13px;position:relative;z-index:1';
  malen = () => {
    leiste.innerHTML = '<b style="margin-right:6px">Vorschau mit erfundenen Werten</b>' + Object.keys(FAELLE).map(k => '<button data-fall="' + k + '" style="min-height:30px;padding:0 11px;font-size:12.5px;border-radius:99px" aria-pressed="' + (k === fall) + '">' + FAELLE[k] + '</button>').join('') + '<a href="einrichtung.html" style="color:var(--a);font-weight:600;margin-left:6px">Einrichtung ansehen</a>';
  };
  leiste.addEventListener('click', ev => {
    const k = ev.target.dataset.fall; if (!k) return;
    fall = k; minute = 24; malen();
    if (aktiv) { gesendet = {}; if (k !== 'weg') aktiv.readyState = 1; aktiv.puls(); }
  });
  malen();
  document.body.prepend(leiste);
})();
