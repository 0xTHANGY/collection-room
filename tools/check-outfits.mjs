import { chromium } from '/workspace/nyc-liquor-timeline/node_modules/playwright/index.mjs';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
const base = process.env.OUTFIT_BASE_URL || 'http://127.0.0.1:8765';
const catalog = JSON.parse(await readFile(new URL('../data/catalog.json', import.meta.url)));
const tags = JSON.parse(await readFile(new URL('../data/outfit-tags.json', import.meta.url)));
const ids = new Set(catalog.items.map(item => item.id));
const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_BIN || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const page = await browser.newPage();
const errors=[]; page.on('pageerror', e=>errors.push(e.message)); page.on('console', m=>{if(m.type()==='error') errors.push(m.text())});
await page.goto(`${base}/?outfit-test=1#/outfit`);
await page.waitForFunction(()=>window.__outfitTest);
const result = await page.evaluate(async ({weather, occasion, catalogIds, tagIds}) => {
 const api=window.__outfitTest, items=await api.load(), report=[];
 const catalogSet=new Set(catalogIds), tagSet=new Set(tagIds);
 for(const w of weather) for(const o of occasion) {
  const found=api.find(items,w,o), outfits=found.outfits;
  let pages=0, extras=new Set();
  if(outfits.length){
   // Ordering only permutes candidates; check global candidate uniqueness once,
   // then visit every actual page boundary (including the wrapped final page).
   const allSets=outfits.map(x=>x.pieces.map(v=>v.item.id).sort().join(','));
   if(new Set(allSets).size!==allSets.length) throw new Error(`${w}/${o}: duplicate candidate item sets`);
   api.orderPage(outfits,0);
   for(let start=0;start<outfits.length;start+=api.pageSize){
    const p=api.getPage(outfits,start); pages++;
    const pageSets=p.map(x=>x.pieces.map(v=>v.item.id).sort().join(','));
    if(new Set(pageSets).size!==pageSets.length) throw new Error(`${w}/${o}: duplicate item sets within page at ${start}`);
    for(const outfit of p){
     const layers=outfit.pieces.map(x=>x.tag.layer), core=(layers.includes('内搭')||layers.includes('中层'))&&layers.includes('下装')&&layers.includes('鞋') || layers.includes('连身')&&layers.includes('鞋');
     if(!core || ((w==='冷'||w==='雨')&&!layers.includes('外层'))) throw new Error(`${w}/${o}: incomplete layer set ${layers}`);
     const optional=layers.filter(x=>['包','帽','配饰'].includes(x)); if(optional.length>1) throw new Error(`${w}/${o}: multiple extras`);
     for(const piece of outfit.pieces){if(!catalogSet.has(piece.item.id)||!tagSet.has(piece.item.id))throw new Error(`${w}/${o}: unknown id ${piece.item.id}`);if(!piece.tag.weather.includes(w)||!piece.tag.occasion.includes(o))throw new Error(`${w}/${o}: unmatched ${piece.item.id}`);if(optional.includes(piece.tag.layer)) extras.add(piece.item.id)}
    }
   }
  }
  report.push({weather:w,occasion:o,distinct:outfits.length,pages,extras:extras.size});
 }
 return report;
},{weather:['晴','雨','冷','热'],occasion:['运动','休闲','正装'],catalogIds:[...ids],tagIds:Object.keys(tags)});
const missing=await page.evaluate(async()=>{const imgs=[...document.querySelectorAll('#outfit-card img')]; imgs.forEach(i=>i.loading='eager'); await Promise.all(imgs.map(i=>i.complete?Promise.resolve():new Promise(resolve=>{i.addEventListener('load',resolve,{once:true});i.addEventListener('error',resolve,{once:true})}))); return imgs.filter(i=>!i.naturalWidth).map(i=>i.src)});
if(missing.length) errors.push(`images failed: ${missing.slice(0,8).join(', ')}`);
await browser.close();
if(errors.length){console.error(errors.join('\n'));process.exit(1)}
for(const r of result) console.log(`${r.weather}+${r.occasion}: ${r.distinct} distinct outfits; ${r.pages} pages checked; ${r.extras} extras shown`);
