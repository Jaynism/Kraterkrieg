#!/usr/bin/env node
// Kraterkrieg – LAN-Server (ohne externe Abhängigkeiten, Node.js >= 16)
// Start:  node server.js [port]
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const os = require('os');

const PORT = +(process.argv[2] || process.env.PORT || 8080);
const GAME_FILE = path.join(__dirname, 'kraterkrieg.html');
const SPECIES = ['affe', 'katze', 'ente', 'igel', 'hoernchen', 'dino', 'ziege', 'fuchs', 'adler', 'delfin', 'schnecke', 'kobold', 'pinguin', 'frosch', 'roboter', 'pilz'];   // alle Fraktionen aus kraterkrieg.html (SPECIES)
const TEAM_NAMES = ['Affenbande', 'Katzenclan', 'Entengang', 'Igeltrupp', 'Hörnchenhorde', 'Dinodynastie', 'Ziegenrudel', 'Fuchsbau'];
const MAXT = 8;   // bis zu 8 Teams pro Raum

// ------------------------------------------------------------ Log (Ordner logs/ neben server.js)
const LOG_DIR = path.join(__dirname, 'logs');
try { fs.mkdirSync(LOG_DIR, {recursive: true}); } catch (e) {}
let logStream = null, logDay = '';
function slog(msg) {
  const d = new Date(), day = d.toISOString().slice(0, 10);
  const line = `${d.toTimeString().slice(0, 8)}.${String(d.getMilliseconds()).padStart(3, '0')} ${msg}\n`;
  try {
    if (day !== logDay) { if (logStream) logStream.end(); logDay = day; logStream = fs.createWriteStream(path.join(LOG_DIR, `server-${day}.log`), {flags: 'a'}); }
    logStream.write(line);
  } catch (e) {}
}
process.on('uncaughtException', e => { slog('ABSTURZ ' + (e && e.stack || e)); console.error(e); });

// Spielversion = Prüfsumme der HTML-Datei (wird beim Ausliefern in die Seite geschrieben)
let BUILD = '', buildMtime = 0, gameHtml = null;
function loadGame() {
  try {
    const st = fs.statSync(GAME_FILE);
    if (gameHtml && st.mtimeMs === buildMtime) return true;
    const raw = fs.readFileSync(GAME_FILE, 'utf8');
    BUILD = crypto.createHash('md5').update(raw).digest('hex').slice(0, 10);
    gameHtml = Buffer.from(raw.replace("'__KK_BUILD__'", "'" + BUILD + "'"), 'utf8');
    buildMtime = st.mtimeMs;
    return true;
  } catch (e) { return false; }
}

const clients = new Map();
const rooms = new Map();
let nextId = 1;

const clean = (s, n = 24) => String(s == null ? '' : s).replace(/[<>&"]/g, '').trim().slice(0, n);

// ------------------------------------------------------------ WebSocket (RFC 6455, minimal)
class WSClient {
  constructor(sock) {
    this.sock = sock; this.buf = Buffer.alloc(0); this.frag = [];
    this.id = 'p' + (nextId++); this.name = 'Spieler ' + this.id.slice(1);
    this.room = null; this.alive = true; this.lastSeen = Date.now();
    sock.setNoDelay(true);
    sock.on('data', d => this.onData(d));
    sock.on('close', () => this.onClose());
    sock.on('error', () => this.onClose());
  }
  onData(d) {
    this.lastSeen = Date.now();
    this.buf = this.buf.length ? Buffer.concat([this.buf, d]) : d;
    for (;;) {
      if (this.buf.length < 2) return;
      const b0 = this.buf[0], b1 = this.buf[1], op = b0 & 15, fin = b0 & 128, masked = b1 & 128;
      let len = b1 & 127, off = 2;
      if (len === 126) { if (this.buf.length < 4) return; len = this.buf.readUInt16BE(2); off = 4; }
      else if (len === 127) { if (this.buf.length < 10) return; len = Number(this.buf.readBigUInt64BE(2)); off = 10; }
      if (len > 64 * 1024 * 1024) { this.close(); return; }
      const maskOff = off;
      if (masked) off += 4;
      if (this.buf.length < off + len) return;
      let payload = Buffer.from(this.buf.subarray(off, off + len));
      if (masked) { const m = this.buf.subarray(maskOff, maskOff + 4); for (let i = 0; i < payload.length; i++) payload[i] ^= m[i & 3]; }
      this.buf = this.buf.subarray(off + len);
      if (op === 8) { this.close(); return; }
      if (op === 9) { this.raw(10, payload); continue; }
      if (op === 10) continue;
      this.frag.push(payload);
      if (fin) {
        const msg = Buffer.concat(this.frag).toString('utf8');
        this.frag = [];
        try { onMessage(this, msg); } catch (e) { console.error('Fehler bei Nachricht:', e); }
      }
    }
  }
  raw(op, payload) {
    if (!this.alive) return;
    const len = payload.length;
    let h;
    if (len < 126) h = Buffer.from([0x80 | op, len]);
    else if (len < 65536) { h = Buffer.alloc(4); h[0] = 0x80 | op; h[1] = 126; h.writeUInt16BE(len, 2); }
    else { h = Buffer.alloc(10); h[0] = 0x80 | op; h[1] = 127; h.writeBigUInt64BE(BigInt(len), 2); }
    this.sock.write(Buffer.concat([h, payload]));
  }
  sendStr(s) { this.raw(1, Buffer.from(s, 'utf8')); }
  send(obj) { this.sendStr(JSON.stringify(obj)); }
  close() { if (!this.alive) return; try { this.raw(8, Buffer.alloc(0)); } catch (e) {} try { this.sock.end(); } catch (e) {} this.onClose(); }
  onClose() {
    if (!this.alive) return;
    this.alive = false;
    clients.delete(this.id);
    leaveRoom(this);
    broadcastRooms();
    try { this.sock.destroy(); } catch (e) {}
    console.log(`- ${this.name} getrennt (${clients.size} verbunden)`);
    slog(`- ${this.name} (${this.id}) getrennt · ${clients.size} verbunden · verworfene Snapshots an ihn: ${this.dropped || 0}`);
  }
}

// ------------------------------------------------------------ Räume
function roomSummary(r) {
  return {id: r.id, name: r.name, hostName: clients.get(r.host)?.name || '?', members: r.members.size,
    players: r.slots.filter(s => s.type === 'player').length, cpus: r.slots.filter(s => s.type === 'cpu').length,
    open: r.slots.filter(s => s.type === 'open').length, state: r.state};
}
function roomFull(r) {
  return {id: r.id, name: r.name, host: r.host, state: r.state, settings: r.settings, slots: r.slots,
    members: [...r.members].map(id => ({id, name: clients.get(id)?.name || '?'}))};
}
function broadcastRooms() {
  const msg = JSON.stringify({t: 'rooms', rooms: [...rooms.values()].map(roomSummary)});
  for (const c of clients.values()) c.sendStr(msg);
}
function sendRoomState(r) {
  const msg = JSON.stringify({t: 'roomState', room: roomFull(r)});
  for (const id of r.members) clients.get(id)?.sendStr(msg);
}
function createRoom(c, name) {
  leaveRoom(c);
  const r = {id: 'r' + (nextId++), name: clean(name) || c.name + 's Raum', host: c.id, members: new Set([c.id]), state: 'lobby', settings: null, chat: [],
    slots: Array.from({length: MAXT}, (_, i) => i).map(i => ({type: i === 0 ? 'player' : i === 1 ? 'open' : i === 2 ? 'cpu' : 'off',
      player: i === 0 ? c.id : null, playerName: i === 0 ? c.name : null, name: TEAM_NAMES[i], species: SPECIES[i], ally: i % 2}))};
  rooms.set(r.id, r);
  c.room = r.id;
  c.send({t: 'joined', room: r.id, host: true});
  sendRoomState(r); broadcastRooms();
  console.log(`+ Raum „${r.name}“ erstellt von ${c.name}`);
  slog(`Raum „${r.name}“ (${r.id}) erstellt von ${c.name}`);
}
function joinRoom(c, id) {
  const r = rooms.get(id);
  if (!r) { c.send({t: 'error', msg: 'Diesen Raum gibt es nicht mehr.'}); return; }
  if (c.room === r.id) return;
  leaveRoom(c);
  r.members.add(c.id); c.room = r.id;
  if (r.state === 'lobby') {
    // erst offene, dann abgeschaltete Plätze vergeben – sonst stand ein 3./4. Spieler ohne Team da
    const s = r.slots.find(s => s.type === 'open') || r.slots.find(s => s.type === 'off');
    if (s) { s.type = 'player'; s.player = c.id; s.playerName = c.name; }
  }
  c.send({t: 'joined', room: r.id, host: false});
  c.send({t: 'chatHistory', list: r.chat});
  sendRoomState(r);
  roomChat(r, {sys: true, text: `${c.name} ist dem Raum beigetreten${r.state === 'playing' ? ' (schaut zu)' : ''}.`, ts: Date.now()});
  clients.get(r.host)?.send({t: 'memberJoined', id: c.id, name: c.name});
  broadcastRooms();
  console.log(`  ${c.name} betritt „${r.name}“`);
  slog(`${c.name} betritt „${r.name}“ (${r.state}) · Plätze: ${r.slots.map(s => s.type + (s.playerName ? ':' + s.playerName : '')).join(', ')}`);
}
function leaveRoom(c, kicked = false) {
  const r = c.room && rooms.get(c.room);
  c.room = null;
  if (!r) return;
  r.members.delete(c.id);
  if (r.host === c.id) {
    for (const id of r.members) {
      const m = clients.get(id);
      if (m) { m.room = null; m.send({t: 'closed', reason: 'Der Host hat den Raum geschlossen.'}); }
    }
    rooms.delete(r.id);
    console.log(`- Raum „${r.name}“ geschlossen`);
    slog(`Raum „${r.name}“ geschlossen (Host ${c.name} weg)`);
  } else {
    for (const s of r.slots) if (s.player === c.id) { s.type = r.state === 'lobby' ? 'open' : 'cpu'; s.player = null; s.playerName = null; }
    clients.get(r.host)?.send({t: 'memberLeft', id: c.id, name: c.name});
    slog(`${c.name} verlässt „${r.name}“`);
    sendRoomState(r);
    roomChat(r, {sys: true, text: kicked ? `${c.name} wurde vom Host aus dem Raum geworfen.` : `${c.name} hat den Raum verlassen.`, ts: Date.now()});
  }
  broadcastRooms();
}
function roomChat(r, msg) {
  r.chat.push(msg);
  if (r.chat.length > 60) r.chat.shift();
  const out = JSON.stringify({t: 'chat', ...msg});
  for (const id of r.members) clients.get(id)?.sendStr(out);
}
function freeSlotsOf(r, id) { for (const s of r.slots) if (s.player === id) { s.type = 'open'; s.player = null; s.playerName = null; } }

function onMessage(c, str) {
  // Schnelles Relay ohne JSON-Parsing:  R|ziel|payload  ->  R|absender|payload
  // R = zuverlässig, L = verlustbehaftet (Spielstand-Snapshots). L-Nachrichten werden nur weitergegeben, solange der
  // Empfänger die vorigen bestätigt hat (A|anzahl). So staut sich nichts in Netzwerk-/Betriebssystem-Puffern
  // (WLAN!) – sonst kämen veraltete Stände sekundenlang hinterher und die wichtigen R-Nachrichten warten dahinter.
  const c0 = str.charCodeAt(0);
  if (c0 === 65 && str.charCodeAt(1) === 124) { c.lAck = +str.slice(2) || 0; c.ackOn = true; return; }
  if ((c0 === 82 || c0 === 76) && str.charCodeAt(1) === 124) {
    const r = c.room && rooms.get(c.room);
    if (!r) return;
    const lossy = c0 === 76;
    if (lossy) { c.lIn = (c.lIn || 0) + 1; c.lastL = Date.now(); }
    const i2 = str.indexOf('|', 2), to = str.slice(2, i2), out = (lossy ? 'L|' : 'R|') + c.id + str.slice(i2);
    const deliver = id => {
      const t = clients.get(id);
      if (!t) return;
      if (lossy) {
        if (t.sock.writableLength > 16 * 1024 || (t.ackOn && (t.lOut || 0) - (t.lAck || 0) > 12)) { t.dropped = (t.dropped || 0) + 1; return; }
        t.lOut = (t.lOut || 0) + 1;
      }
      t.sendStr(out);
    };
    if (to === 'host') deliver(r.host);
    else if (to === 'all') { for (const id of r.members) if (id !== c.id) deliver(id); }
    else if (r.members.has(to)) deliver(to);
    return;
  }
  let m; try { m = JSON.parse(str); } catch (e) { return; }
  if (c.outdated && m.t !== 'hello' && m.t !== 'log') { if (m.t === 'join' || m.t === 'create') c.send({t: 'error', msg: 'Veraltete Spielversion – bitte die Seite neu laden (F5)!'}); return; }
  const r = c.room && rooms.get(c.room);
  const isHost = r && r.host === c.id;
  switch (m.t) {
    case 'hello':
      loadGame();
      if (m.build !== BUILD) {
        // veraltete Seite (z. B. nach Server-Update nicht neu geladen): neue Seiten laden sich selbst neu,
        // ganz alte verstehen 'reload' nicht und bekommen einen Hinweis; beitreten dürfen beide nicht
        c.outdated = true;
        c.send({t: 'reload', build: BUILD});
        c.send({t: 'error', msg: 'Veraltete Spielversion – bitte die Seite neu laden (F5)!'});
        slog(`Veraltete Seite von ${c.ip} (${m.name || '?'}, Version ${m.build || 'alt'} statt ${BUILD}) – zum Neuladen aufgefordert`);
        break;
      }
      c.name = clean(m.name, 36) || c.name;
      c.send({t: 'welcome', id: c.id, name: c.name});
      c.send({t: 'rooms', rooms: [...rooms.values()].map(roomSummary)});
      console.log(`+ ${c.name} verbunden (${clients.size} verbunden)`);
      slog(`+ ${c.name} (${c.id}) verbunden von ${c.ip} · ${clients.size} verbunden`);
      break;
    case 'name': {
      const old = c.name;
      c.name = clean(m.name, 36) || c.name;
      if (old !== c.name) slog(`${old} (${c.id}) heißt jetzt ${c.name}`);
      if (r) { for (const s of r.slots) if (s.player === c.id) s.playerName = c.name; sendRoomState(r); }
      broadcastRooms();
      break;
    }
    case 'chat': {
      if (!r) break;
      const now = Date.now();
      c.chatTimes = (c.chatTimes || []).filter(t => now - t < 4000);
      if (c.chatTimes.length >= 6) { c.send({t: 'chat', sys: true, text: 'Nicht so schnell – kurz warten.', ts: now}); break; }
      const text = String(m.text == null ? '' : m.text).replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 200);
      if (!text) break;
      c.chatTimes.push(now);
      roomChat(r, {id: c.id, name: c.name, text, ts: now});
      break;
    }
    case 'list': c.send({t: 'rooms', rooms: [...rooms.values()].map(roomSummary)}); break;
    case 'create': createRoom(c, m.name); break;
    case 'join': joinRoom(c, m.id); break;
    case 'leave': leaveRoom(c); broadcastRooms(); break;
    case 'rename': if (isHost) { r.name = clean(m.name) || r.name; sendRoomState(r); broadcastRooms(); } break;
    case 'settings': if (isHost) { r.settings = m.s; sendRoomState(r); } break;
    case 'state': if (isHost && (m.s === 'lobby' || m.s === 'playing')) { r.state = m.s; r.hostQuiet = false; c.lastL = Date.now(); sendRoomState(r); broadcastRooms(); slog(`Raum „${r.name}“: ${m.s === 'playing' ? 'Spiel startet' : 'zurück in die Lobby'} · Mitglieder: ${[...r.members].map(id => clients.get(id)?.name).join(', ')}`); } break;
    case 'log': {   // Spieler schickt sein Protokoll (F8)
      const stamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-');
      const file = `client-${String(m.name || c.name).replace(/[^\wäöüÄÖÜß-]/g, '_').slice(0, 20)}-${stamp}.txt`;
      try { fs.writeFileSync(path.join(LOG_DIR, file), String(m.text || '').slice(0, 2000000)); slog(`Log von ${c.name} gespeichert: logs/${file}`); console.log(`  📜 Log von ${c.name} gespeichert: logs/${file}`); } catch (e) { slog('Log speichern fehlgeschlagen: ' + e); }
      break;
    }
    case 'kick': {   // Host wirft einen Spieler aus dem Raum
      if (!isHost || m.id === c.id || !r.members.has(m.id)) break;
      const t = clients.get(m.id); if (!t) break;
      slog(`${c.name} wirft ${t.name} aus „${r.name}“`);
      leaveRoom(t, true);
      t.send({t: 'closed', reason: `Du wurdest vom Host aus dem Raum „${r.name}“ geworfen.`});
      t.send({t: 'rooms', rooms: [...rooms.values()].map(roomSummary)});
      break;
    }
    case 'slotSet': {
      if (!r || !(m.i >= 0 && m.i < MAXT)) break;
      const s = r.slots[m.i], own = s.player === c.id, p = m.patch || {};
      if (!isHost && !own) break;
      if (typeof p.name === 'string') s.name = clean(p.name, 36) || s.name;
      if (SPECIES.includes(p.species)) s.species = p.species;
      if (isHost && Number.isInteger(p.ally) && p.ally >= 0 && p.ally < 4) s.ally = p.ally;   // Allianz (Team Deathmatch / CTF)
      if (isHost && ['open', 'cpu', 'off'].includes(p.type)) { s.type = p.type; s.player = null; s.playerName = null; }
      sendRoomState(r); broadcastRooms();
      break;
    }
    case 'slotClaim': {
      if (!r || !(m.i >= 0 && m.i < MAXT)) break;
      const s = r.slots[m.i];
      if (s.type === 'open' || (isHost && s.type !== 'player')) {
        freeSlotsOf(r, c.id);
        s.type = 'player'; s.player = c.id; s.playerName = c.name;
        sendRoomState(r); broadcastRooms();
      }
      break;
    }
    case 'slotAssign': {   // Host setzt einen Zuschauer auf einen Platz
      if (!isHost || !(m.i >= 0 && m.i < MAXT) || !r.members.has(m.id)) break;
      const s = r.slots[m.i], t = clients.get(m.id);
      if (!t || s.type === 'player') break;
      freeSlotsOf(r, m.id);
      s.type = 'player'; s.player = m.id; s.playerName = t.name;
      sendRoomState(r); broadcastRooms();
      break;
    }
    case 'slotFree': {
      if (!r || !(m.i >= 0 && m.i < MAXT)) break;
      const s = r.slots[m.i];
      if (s.type === 'player' && (s.player === c.id || isHost)) { s.type = 'open'; s.player = null; s.playerName = null; sendRoomState(r); broadcastRooms(); }
      break;
    }
  }
}

// ------------------------------------------------------------ HTTP
const server = http.createServer((req, res) => {
  const url = req.url.split('?')[0];
  if (url === '/' || url === '/index.html' || url === '/kraterkrieg.html') {
    if (!loadGame()) { res.writeHead(500, {'Content-Type': 'text/plain; charset=utf-8'}); res.end('kraterkrieg.html nicht gefunden – sie muss im selben Ordner wie server.js liegen.'); return; }
    res.writeHead(200, {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store'});
    res.end(gameHtml);
    return;
  }
  res.writeHead(404, {'Content-Type': 'text/plain; charset=utf-8'}); res.end('Nicht gefunden');
});
server.on('upgrade', (req, socket) => {
  if (req.url.split('?')[0] !== '/ws' || !req.headers['sec-websocket-key']) { socket.destroy(); return; }
  const accept = crypto.createHash('sha1').update(req.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  socket.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + accept + '\r\n\r\n');
  const c = new WSClient(socket);
  c.ip = (req.socket.remoteAddress || '').replace('::ffff:', '');
  clients.set(c.id, c);
});
// Host verstummt? (Spiel hängt beim Host) – im Log festhalten
setInterval(() => {
  const now = Date.now();
  for (const r of rooms.values()) {
    if (r.state !== 'playing') continue;
    const h = clients.get(r.host); if (!h) continue;
    const quiet = now - (h.lastL || now);
    if (quiet > 3000 && !r.hostQuiet) { r.hostQuiet = now - quiet; slog(`HÄNGER? Host ${h.name} schickt in „${r.name}“ seit ${Math.round(quiet / 1000)} s keine Spielstände (Sendepuffer ${h.sock.writableLength} B)`); }
    else if (quiet < 1000 && r.hostQuiet) { slog(`Host ${h.name} sendet wieder (still für ${Math.round((now - r.hostQuiet) / 1000)} s)`); r.hostQuiet = false; }
  }
}, 1000);
setInterval(() => {
  for (const r of rooms.values()) if (r.state === 'playing') {
    slog(`Puls „${r.name}“: ` + [...r.members].map(id => { const c = clients.get(id); return c ? `${c.name}${id === r.host ? '(Host)' : ''} rein=${c.lIn || 0} raus=${c.lOut || 0} bestätigt=${c.lAck || 0} verworfen=${c.dropped || 0} puffer=${c.sock.writableLength}` : id; }).join(' · '));
  }
}, 30000);
// Snapshots des Absenders bestätigen (Flusskontrolle für dessen Upload)
setInterval(() => {
  for (const c of clients.values()) if (c.lIn !== c.lInAcked) { c.lInAcked = c.lIn; c.sendStr('A|' + c.lIn); }
}, 50);
setInterval(() => {
  const now = Date.now();
  for (const c of clients.values()) { if (now - c.lastSeen > 60000) c.close(); else c.raw(9, Buffer.alloc(0)); }
}, 20000);

server.on('error', e => {
  if (e.code === 'EADDRINUSE') console.error(`Port ${PORT} ist belegt. Anderen Port wählen:  node server.js 8081`);
  else console.error(e);
  process.exit(1);
});
server.listen(PORT, '0.0.0.0', () => {
  const ips = Object.values(os.networkInterfaces()).flat()
    .filter(i => i && (i.family === 'IPv4' || i.family === 4) && !i.internal).map(i => i.address);
  console.log('\n  💥 Kraterkrieg-Server läuft!\n');
  console.log(`  Auf diesem Rechner:   http://localhost:${PORT}`);
  for (const ip of ips) console.log(`  Für deine Freunde:    http://${ip}:${PORT}`);
  console.log('\n  Beenden mit Strg+C · Logs im Ordner logs/\n');
  slog(`Server gestartet auf Port ${PORT} (${ips.join(', ') || 'keine LAN-IP'})`);
});
