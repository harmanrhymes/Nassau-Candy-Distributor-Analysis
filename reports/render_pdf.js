// node render_pdf.js <input.html> <output.pdf> [slides|a4]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [inp, out, mode] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(inp), { waitUntil: 'networkidle' });
  const opts = mode === 'slides' ? { width: '1280px', height: '720px', printBackground: true }
                                 : { format: 'A4', printBackground: true, margin: { top: '18mm', bottom: '18mm', left: '16mm', right: '16mm' } };
  await p.pdf({ path: out, ...opts });
  await b.close();
  console.log('wrote', out);
})();
