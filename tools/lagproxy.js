// TCP-Proxy mit Latenz/Jitter/Aussetzern (Reihenfolge bleibt erhalten, wie bei TCP)
const net = require('net');
const [,, LPORT, TPORT, BASE = '15', JIT = '30', SPIKE = '0'] = process.argv;
const base = +BASE, jit = +JIT, spike = +SPIKE;   // spike: Wahrscheinlichkeit/s eines 250ms-Aussetzers
function pipe(src, dst) {
  let lastT = 0, stallUntil = 0;
  src.on('data', d => {
    const now = Date.now();
    if (spike && Math.random() < spike * 0.016) stallUntil = now + 250;
    const t = Math.max(lastT, now + base + Math.random() * jit, stallUntil);
    lastT = t;
    setTimeout(() => { if (!dst.destroyed) dst.write(d); }, t - now);
  });
  src.on('close', () => setTimeout(() => dst.destroy(), 300));
  src.on('error', () => {});
}
net.createServer(c => { const s = net.connect(+TPORT, '127.0.0.1'); pipe(c, s); pipe(s, c); }).listen(+LPORT);
