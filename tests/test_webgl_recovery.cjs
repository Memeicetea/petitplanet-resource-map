// Run with Node, Playwright, Chrome and THREE_JS_PATH set to the release's three.min.js.
// All requests stay inside Playwright. No service or live game data required.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const html = fs.readFileSync(process.env.SNAPSHOT_VIEW_PATH || path.join(__dirname, '../snapshot_view.html'));
const three = fs.readFileSync(process.env.THREE_JS_PATH || path.join(__dirname, '../map-assets/vendor/three.min.js'));
const origin = 'http://localhost';
const baseline = process.env.WEBGL_BASELINE === '1';
const types = Buffer.alloc(80 * 80), heights = Buffer.alloc(types.length);
for (let i = 0; i < types.length; i++) {
  const x = i % 80 - 40, y = Math.floor(i / 80) - 40;
  const d = Math.hypot(x, y * 1.15) + Math.sin(x / 3) * 1.6;
  types[i] = d > 20 ? 2 : d > 17 ? 4 : d > 15 ? 3 : Math.abs(x-3*Math.sin(y/5)) < 1.3 ? 1 : 0;
  heights[i] = types[i] === 0 && x < -4 && d < 12 ? 2 : 0;
}
const meta = {map_id:'test', terrain_id:'test', grid_region:[0,0,80,80], island_bounds:[18,20,62,60],
  grid_types_b64:types.toString('base64'), grid_heights_b64:heights.toString('base64')};
const entity = {guid:'123', config_id:2, asset_path:'Sim/Creature/3_Fish/MediumShadow.prefab',
  grid_xy:[43,41], world_xyz:[43,0,41]};
const scene = {frame:1, entities:[entity], summary:{with_transform:1}, player:{},
  fish_groups:[{shadow_guids:['123'], shadow_config:2, shadow_grid:[43,41], matched:true, fish_config:41001, star:2}]};
const status = {ok:true, on:false, interval:10, monitoring:false};
const responses = {'/api/live':scene, '/api/terrain':meta, '/api/theme':{theme:'light'},
  '/api/snapshot/status':status, '/api/auto/status':status, '/icons/manifest.json':{by_config:{},by_stem:{}}};

async function test(browser, unavailable) {
  const page = await browser.newPage({viewport:{width:1280,height:760}, serviceWorkers:'block'});
  page.setDefaultTimeout(15000);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  if (unavailable) await page.addInitScript(() => {
    const real = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function(type, ...args) {
      return type.includes('webgl') ? null : real.call(this, type, ...args);
    };
  });
  await page.route('**/*', route => {
    const url = new URL(route.request().url()), p = url.pathname;
    if (url.origin !== origin || route.request().method() !== 'GET') {
      errors.push('Unexpected request: '+p);
      return route.abort();
    }
    if (p === '/') return route.fulfill({contentType:'text/html; charset=utf-8',body:html});
    if (p.endsWith('/three.min.js')) return route.fulfill({contentType:'application/javascript',body:three});
    if (p.endsWith('/road-palette.js')) return route.fulfill({contentType:'application/javascript',body:'window.ROAD_PALETTE={};'});
    if (p.startsWith('/api/') || p.endsWith('.json')) return route.fulfill({json:responses[p] || {}});
    return route.fulfill({status:404,body:''});
  });
  await page.goto(origin);
  await page.locator('#announceClose').click();
  await page.waitForFunction(() => state.terrainReady && state.data && state.hits.length);
  await page.evaluate(() => {
    Object.assign(cam, {tx:40,tz:40,zoom:14,panX:-100,panY:0});
    redraw(true);
  });
  const screenshot = async name => {
    if (process.env.WEBGL_SCREENSHOT) await page.screenshot({path:process.env.WEBGL_SCREENSHOT+name+'.png',
      clip:{x:170,y:125,width:740,height:500}});
  };
  if (unavailable) {
    assert(await page.evaluate(() => !terrainGL && !models3D && ctx.getImageData(10,10,1,1).data[3] > 0));
    console.log('PASS startup without WebGL');
  } else {
    await page.waitForFunction(() => terrainGL?.ready && models3D?.ready);
    const camera = await page.evaluate(() => JSON.stringify(cam));
    await screenshot('initial');
    await page.evaluate(() => {
      window.loss = terrainGL.renderer.getContext().getExtension('WEBGL_lose_context');
      window.loss.loseContext();
    });
    await page.waitForFunction(() => terrainGL.renderer.getContext().isContextLost());
    if (baseline) {
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      assert(await page.evaluate(() => terrainGL.ready && ctx.getImageData(10,10,1,1).data[3] === 0));
      await screenshot('lost');
      return;
    }
    await page.waitForFunction(() => !terrainGL.ready && ctx.getImageData(10,10,1,1).data[3] > 0);
    await screenshot('lost');
    assert(await page.evaluate(() => state.hits.some(h => h.guid === '123') && models3D.ready));
    await page.evaluate(() => window.loss.restoreContext());
    await page.waitForFunction(() => terrainGL.ready && ctx.getImageData(10,10,1,1).data[3] === 0 &&
      terrainGL.renderer.info.render.triangles > 0 && state.hits.length);
    await screenshot('restored');
    await page.evaluate(() => {
      window.modelLoss = models3D.renderer.getContext().getExtension('WEBGL_lose_context');
      window.modelLoss.loseContext();
    });
    await page.waitForFunction(() => !models3D.ready && terrainGL.ready);
    await page.evaluate(() => window.modelLoss.restoreContext());
    await page.waitForFunction(() => models3D.ready && terrainGL.ready);
    assert.equal(await page.evaluate(() => JSON.stringify(cam)), camera);
    console.log('PASS terrain and model context loss, fallback, restoration and camera');
  }
  assert.deepEqual(errors, []);
  await page.close();
}
(async () => {
  const browser = await chromium.launch({channel:'chrome', headless:true, args:['--use-angle=swiftshader']});
  try {
    await test(browser, false);
    if (!baseline) await test(browser, true);
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode=1; });
