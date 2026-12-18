// Run with Playwright and Chromium. --export refreshes the reference SVGs.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const profileDir = path.join(root, 'layouts');
const file = name => path.join(profileDir, name);
const read = name => JSON.parse(fs.readFileSync(file(name), 'utf8'));
const exporting = process.argv.includes('--export') || process.argv.includes('--exportar');

async function download(page, selector) {
  const pending = page.waitForEvent('download');
  await page.locator(selector).click();
  const result = await pending;
  return fs.readFileSync(await result.path(), 'utf8');
}

async function check(page) {
  const errors = [];
  page.on('pageerror', err => errors.push(err));
  await page.goto(pathToFileURL(path.join(root, 'molde.html')).href);
  const box = () => page.locator('#pad').boundingBox();
  const original = await box();
  assert(Math.abs(original.width * .2628 - 120) < .01);
  assert(Math.abs(original.height * .2628 - 75) < .01);
  assert.deepEqual(await page.evaluate(() => profile), read('qwerty.json'));
  await page.locator('#designer summary').click();
  for (const name of fs.readdirSync(profileDir).filter(n => n.endsWith('.json'))) {
    const data = read(name);
    await page.locator('#inputFile').setInputFiles(file(name));
    await page.waitForFunction(n => document.querySelector('#profileName').textContent === n, data.name);
    const labels = css => page.locator(css).allTextContents();
    assert.equal((await labels('#letters text')).join(''), data.letters.join('').toUpperCase());
    assert.equal((await labels('#symbols text')).join(''), data.symbols.join(''));
    assert.deepEqual(await labels('#djLayer text[y="20.5"]'),
      [...data.dj].map(c => ({S:'SYNC', L:'4 ↻'}[c] || c)));
    assert.deepEqual(JSON.parse(await download(page, '#saveProfile')), data);
  }
  await page.locator('#r0').fill('qqqqqqqqqq');
  assert(await page.locator('#saveProfile').isDisabled());
  await page.locator('#restoreProfile').click();
  assert(await page.locator('#saveProfile').isEnabled());
  for (const [name, dj, only] of [['teclado',false,false],['dj',true,false],['dj-limpo',true,true]]) {
    await page.locator('#dj').setChecked(dj);
    await page.locator('#only').setChecked(only);
    const svg = await download(page, '#svgExport');
    assert(svg.includes('width="120mm"') && svg.includes('height="75mm"'));
    assert.equal(svg.includes('id="djLayer"'),dj);
    assert.equal(svg.includes('id="original"'),!only);
    assert.equal(svg.includes('id="extras"'),!dj);
    assert.equal(svg.includes('>Esc</text>'), !dj);
    if (!dj) {
      const pos = await page.locator('#extras text').filter({hasText:/^Esc$/}).evaluate(node =>
        [node.getAttribute('x'),node.getAttribute('y')]);
      assert.deepEqual(pos, ['6','4.5']);
      assert((await page.locator('#cuts').getAttribute('d')).includes('M12 0V9'));
    }
    assert(!svg.includes('<script'));
    if (exporting) fs.writeFileSync(file('svg/'+name+'.svg'), svg+'\n');
    await page.locator('#copy').click();
    const copy = await box();
    assert.equal(copy.width, original.width);
    assert.equal(copy.height, original.height);
    await page.keyboard.press('Escape');
  }
  assert.equal(await page.locator('html').getAttribute('lang'), 'en');
  assert.equal(await page.locator('h1').innerText(), 'Touchpad template');
  const {letters, symbols, dj} = read('qwerty.json');
  const legacy = {nome:'Legacy', letras:letters, simbolos:symbols, dj};
  for (const lang of ['en','pt-BR']) {
    if (lang === 'pt-BR') {
      await page.locator('#language').click();
      await page.waitForURL('**/molde.html?lang=pt-BR');
      assert.equal(await page.locator('html').getAttribute('lang'), lang);
      assert.equal(await page.locator('h1').innerText(), 'Molde do touchpad');
      assert.equal((await box()).width, original.width);
      assert.equal((await box()).height, original.height);
      await page.locator('#designer summary').click();
      assert.match(await page.locator('#feedback').textContent(), /pronto/);
    }
    await page.locator('#inputFile').setInputFiles({
      name:'legacy.json', mimeType:'application/json', buffer:Buffer.from(JSON.stringify(legacy))
    });
    await page.waitForFunction(() => document.querySelector('#profileName').textContent === 'Legacy');
    assert.deepEqual(JSON.parse(await download(page, '#saveProfile')), {name:'Legacy',letters,symbols,dj});
  }
  await page.locator('#language').click();
  await page.waitForURL('**/molde.html');
  assert.equal(await page.locator('html').getAttribute('lang'), 'en');
  assert.deepEqual(errors, []);
}
(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME || undefined});
  try {
    const page = await browser.newPage({viewport:{width:2560,height:1080}});
    await check(page);
    console.log('Profiles, exports and template dimensions passed');
  } finally {
    await browser.close();
  }
})().catch(err => {console.error(err);process.exitCode = 1});
