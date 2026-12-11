/* Usage: PLAYWRIGHT_PATH=/path/to/playwright node tools/check_living_field.cjs [base URL] */
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const fs = require('fs');
const base = process.argv[2] || 'http://127.0.0.1:8078';
const results = [];
const artifacts = process.env.TEST_ARTIFACT_DIR || '/home/ubuntu';
fs.mkdirSync(artifacts,{recursive:true});
function assert(name, value) { results.push({name, pass:!!value}); if (!value) throw Error(name); }
(async () => {
 const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || '/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 try {
 for (const variant of ['desktop','mobile','reduced','fallback','no-js']) {
  const context = await browser.newContext({viewport:variant==='mobile'?{width:390,height:844}:{width:1280,height:900}, reducedMotion:variant==='reduced'?'reduce':'no-preference',javaScriptEnabled:variant!=='no-js',acceptDownloads:true});
  if(variant==='fallback') await context.route('**/assets/three.module-0.170.0.js',r=>r.abort());
  const page = await context.newPage(), errors=[]; page.on('pageerror',e=>errors.push(e.message));
  await page.addInitScript(()=>{ window.fieldRafCount=0; const raf=window.requestAnimationFrame; window.requestAnimationFrame=callback=>raf.call(window,time=>{window.fieldRafCount++;callback(time);}); });
  const response=await page.goto(base+'/',{waitUntil:'networkidle'});
  assert(variant+' HTTP',response.status()===200);
  assert(variant+' no overflow',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  assert(variant+' identity strip',await page.locator('#identity-reference').isVisible());
  assert(variant+' static experiment',await page.locator('#living-field').textContent().then(t=>t.includes('illustrative')));
  if(variant==='no-js') {assert('no-js no inert lab controls',await page.locator('#fieldNoise').count()===0);await context.close();continue;}
  await page.waitForFunction(()=>!!window.livingFieldState);
  if(variant==='reduced') {
    assert('reduced initially paused',(await page.locator('#modelMotion').textContent()).includes('Resume'));
    await page.locator('#modelMotion').click();await page.waitForTimeout(250);
    const resumedBefore=await page.evaluate(()=>window.fieldRafCount);await page.waitForTimeout(250);
    assert('reduced explicit resume renders',(await page.evaluate(()=>window.fieldRafCount))>resumedBefore);
    await page.locator('#modelMotion').click();
  }
  assert(variant+' initial clear',await page.locator('#fieldResult').textContent().then(t=>t.includes('next step is visible')));
  await page.locator('#fieldNoise').evaluate(e=>{e.value='85';e.dispatchEvent(new Event('input',{bubbles:true}));});
  assert(variant+' clarification',await page.locator('#fieldResult').textContent().then(t=>t.includes('Ask before choosing')));
  await page.locator('#fieldFeedback').uncheck();
  assert(variant+' unresolved',await page.locator('#fieldResult').textContent().then(t=>t.includes('remains unresolved')));
  await page.locator('#fieldRevise').click();
  assert(variant+' revise restores feedback',await page.locator('#fieldFeedback').isChecked());
  await page.locator('[data-field-stage="impact"]').click();
  assert(variant+' stage sync',await page.locator('[data-node="impact"]').getAttribute('aria-pressed')==='true');
  assert(variant+' trace stage',await page.locator('#fieldTrace').textContent().then(t=>t.includes('Impact')));
  await page.locator('[data-field-mode="quiet"]').click();
  assert(variant+' quiet',await page.evaluate(()=>window.livingFieldState.mode==='quiet'));
  await page.waitForTimeout(250); const before=await page.evaluate(()=>window.fieldRafCount); await page.waitForTimeout(250);
  assert(variant+' quiet scheduler settled',(await page.evaluate(()=>window.fieldRafCount))-before<=1);
  await page.locator('#fieldSend').click();
  assert(variant+' signal counted',await page.locator('#fieldTrace').textContent().then(t=>t.includes('1 signals sent')));
  const download=page.waitForEvent('download'); await page.locator('#fieldDownload').click(); const d=await download;
  const file=await d.path();const svg=fs.readFileSync(file,'utf8');assert(variant+' valid local SVG',svg.startsWith('<svg')&&svg.includes('Illustrative local experiment'));
  const link=await page.locator('#fieldShareLink').inputValue();assert(variant+' settings-only replay',/#field=\d+,55,1,quiet,impact$/.test(link));
  await page.goto(link,{waitUntil:'networkidle'});
  assert(variant+' replay state',await page.evaluate(()=>window.livingFieldState.noise===55&&window.livingFieldState.stage==='impact'&&window.livingFieldState.mode==='quiet'));
  await page.locator('#fieldFocus').click();assert(variant+' focus view',await page.locator('.hero-inner').getAttribute('class').then(t=>t.includes('field-focused')));
  await page.keyboard.press('Escape');assert(variant+' escape focus',await page.locator('#fieldFocus').getAttribute('aria-pressed')==='false');
  if((await page.locator('#modelMotion').textContent()).includes('Pause'))await page.locator('#modelMotion').click();
  await page.locator('[data-rotate="right"]').click();await page.locator('#modelReset').click();
  assert(variant+' model reset sync',await page.locator('[data-field-stage="question"]').getAttribute('aria-pressed')==='true');
  await page.locator('#fieldReset').click();assert(variant+' experiment reset',await page.evaluate(()=>window.livingFieldState.noise===20&&window.livingFieldState.feedback===true));
  if(variant==='fallback')assert('fallback available',await page.locator('#modelMode').textContent().then(t=>t.includes('2D')));
  if(variant==='reduced')assert('reduced starts paused',await page.locator('#modelMotion').textContent().then(t=>t.includes('Resume')));
  assert(variant+' no JS errors',errors.length===0);
  await page.locator('#living-field').scrollIntoViewIfNeeded();
  if(variant==='desktop'||variant==='mobile')await page.screenshot({path:artifacts+'/living-field-'+variant+'.png',fullPage:false});
  await context.close();
 }
 } finally {await browser.close();fs.writeFileSync(artifacts+'/living-field-browser-results.json',JSON.stringify(results,null,2)+'\n');}
 console.log('Living field browser checks:',results.length,'passed');
})().catch(e=>{console.error(e);process.exit(1);});
