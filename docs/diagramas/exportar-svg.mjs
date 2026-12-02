// Exporta o "SVG · Claro" de um diagrama da Archify sem abrir o navegador à mão.
// Uso: node docs/diagramas/exportar-svg.mjs <diagrama.html> <saida.svg>
// Abre o HTML num Chrome sem janela, clica no botão do próprio visualizador e grava o arquivo que ele baixaria.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [html, saida] = process.argv.slice(2);
if (!html || !saida) {
  console.error('uso: node exportar-svg.mjs <diagrama.html> <saida.svg>');
  process.exit(2);
}
const candidatos = [
  process.env.CHROME,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
].filter(Boolean);
const chrome = candidatos.find((c) => fs.existsSync(c));
if (!chrome) {
  console.error('Chrome não encontrado: defina a variável CHROME');
  process.exit(2);
}

const perfil = fs.mkdtempSync(path.join(os.tmpdir(), 'exportar-svg-'));
const porta = 9300 + Math.floor(Math.random() * 600);
const proc = spawn(chrome, ['--headless=new', `--remote-debugging-port=${porta}`, `--user-data-dir=${perfil}`,
  '--window-size=1600,1000', 'about:blank'], { stdio: 'ignore' });
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

try {
  let pagina;
  for (let i = 0; i < 75 && !pagina; i++) {
    try {
      const abas = await (await fetch(`http://127.0.0.1:${porta}/json`)).json();
      pagina = abas.find((a) => a.type === 'page');
    } catch { /* o Chrome ainda está abrindo */ }
    if (!pagina) await esperar(200);
  }
  if (!pagina) throw new Error('o Chrome não abriu');
  const ws = new WebSocket(pagina.webSocketDebuggerUrl);
  await new Promise((r, f) => { ws.onopen = r; ws.onerror = f; });
  let id = 0;
  const pendentes = {};
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pendentes[m.id]) { pendentes[m.id](m); delete pendentes[m.id]; } };
  const enviar = (method, params = {}) => new Promise((r) => { const i = ++id; pendentes[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
  const avaliar = async (expression) => (await enviar('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result.result.value;

  await enviar('Page.enable');
  await enviar('Page.navigate', { url: pathToFileURL(path.resolve(html)).href });
  await esperar(3000);
  const clique = await avaliar(`(() => {
    const botao = document.querySelector('button[data-format="svg-light"]');
    if (!botao) return 'sem o botão SVG · Claro';
    window.__svg = null;
    const original = HTMLAnchorElement.prototype.click;
    HTMLAnchorElement.prototype.click = function () {
      fetch(this.href).then((r) => r.text()).then((t) => { window.__svg = t; });
      return original.call(this);
    };
    botao.click();
    return 'ok';
  })()`);
  if (clique !== 'ok') throw new Error(clique);
  let svg = null;
  for (let i = 0; i < 50 && !svg; i++) { await esperar(200); svg = await avaliar('window.__svg'); }
  if (!svg) throw new Error('o visualizador não entregou o SVG');
  fs.writeFileSync(saida, svg.endsWith('\n') ? svg : svg + '\n');
  console.log(`${saida}: ${Buffer.byteLength(svg)} bytes`);
  ws.close();
} catch (erro) {
  console.error(`falhou: ${erro.message}`);
  process.exitCode = 1;
} finally {
  proc.kill();
  await esperar(500);
  fs.rmSync(perfil, { recursive: true, force: true });
}
