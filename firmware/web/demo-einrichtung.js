// Vorschau ohne Gerät: beantwortet die Aufrufe der Einrichtung mit erfundenen Werten.
// ?fall=neu|router|falsch wählt erste Einrichtung, Router weg oder falsches Passwort.
(() => {
  const fall = new URLSearchParams(location.search).get('fall') || 'neu';
  const G = {name: 'Washery', host: 'washery', hotspot: 'Washery', neu: fall !== 'router', protokoll: '', waehlbar: true, erkannt: new URLSearchParams(location.search).get('erkannt') || '', platine: 'XIAO ESP32-C5', pin: 'GPIO10', ghz5: true, werk: fall !== 'router', bus: fall === 'router', verbunden: false, seit: 0};
  let gespeichert = 0;
  const json = o => new Response(JSON.stringify(o), {status: 200});
  window.fetch = async (u, o) => {
    u = String(u);
    if (o && o.method === 'POST') { if (o.body.get('ssid')) gespeichert = Date.now(); return new Response('', {status: 200}); }
    if (u.endsWith('/config.json')) return json({aps: [{ssid: 'Heimnetz', rssi: -48, lock: 1}, {ssid: 'Nachbarnetz', rssi: -71, lock: 1}, {ssid: 'Gastnetz', rssi: -80, lock: 0}]});
    if (u.endsWith('/einrichtung.json')) {
      const s = gespeichert ? (Date.now() - gespeichert) / 1000 : 0;
      return json({...G, verbunden: fall !== 'falsch' && s > 3, seit: fall === 'falsch' && s > 3 ? 50 : Math.floor(s)});
    }
    return json({});
  };
  const ablage = {};
  const speicher = {getItem: k => k in ablage ? ablage[k] : null, setItem: (k, v) => { ablage[k] = String(v); }, removeItem: k => { delete ablage[k]; }};
  try { Object.defineProperty(window, 'localStorage', {value: speicher, configurable: true}); } catch (e) {}
  // Der Knopf am Ende führt in der Vorschau zur Vorschau der Weboberfläche.
  document.addEventListener('click', ev => {
    const a = ev.target.closest('a.knopf'); if (!a) return;
    ev.preventDefault(); location.href = 'index.html';
  }, true);
})();
