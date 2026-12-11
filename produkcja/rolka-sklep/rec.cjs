const {chromium}=require('playwright');const fs=require('fs');
const W=360,H=560,DSF=860/360,B='http://localhost:8765',OUT='/tmp/rs/rec';
const M=[];let n=0;
(async()=>{fs.mkdirSync(OUT,{recursive:true});const b=await chromium.launch();
const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:DSF,isMobile:true,hasTouch:true,userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'});
await c.addInitScript(()=>{localStorage.setItem('aiprints-consent',JSON.stringify({a:false,m:false,t:'2026-12-09',v:1}));
 document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#brk{display:none!important} html{scroll-behavior:auto!important} *{caret-color:transparent}';document.head.appendChild(s)});});
await c.route('**/api/ping.php*',r=>r.fulfill({contentType:'application/json',body:JSON.stringify({ok:true,stripe:true})}));
const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
const snap=async()=>{const f=`${OUT}/f${String(n++).padStart(4,'0')}.jpg`;await p.screenshot({path:f,type:'jpeg',quality:92});return f};
const still=async(s,o={})=>{M.push({s,k:'still',f:await snap(),...o})};
const seq=async(s,fs_)=>{M.push({s,k:'seq',fs:fs_})};
const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
const sy=()=>p.evaluate(()=>scrollY);
const scrollTo=async(s,y,frames=60,sel=null)=>{const y0=await sy();const fsx=[];for(let i=1;i<=frames;i++){const v=y0+(y-y0)*ease(i/frames);await p.evaluate(([v,sel])=>{if(sel)document.querySelector(sel).scrollTop=v;else window.scrollTo(0,v)},[v,sel]);fsx.push(await snap())}await seq(s,fsx)};
const box=async(loc)=>{const bb=await loc.boundingBox();return {x:bb.x,y:bb.y,w:bb.width,h:bb.height}};
const center=async(s,loc,frames=45,frac=.5)=>{const sc=await loc.evaluate(e=>{let a=e.parentElement;while(a&&a!==document.body){const st=getComputedStyle(a);if(/(auto|scroll)/.test(st.overflowY)&&a.scrollHeight>a.clientHeight+2){if(!a.id)a.id='scx'+Math.random().toString(36).slice(2,7);return '#'+a.id}a=a.parentElement}return null});
const bb=await loc.boundingBox();
if(sc){const st=await p.evaluate(q=>document.querySelector(q).scrollTop,sc);const y=Math.max(0,st+bb.y+bb.height/2-H*frac);const fsx=[];for(let i=1;i<=frames;i++){const v=st+(y-st)*ease(i/frames);await p.evaluate(([v,q])=>{document.querySelector(q).scrollTop=v},[v,sc]);fsx.push(await snap())}await seq(s,fsx);return}
const y=(await sy())+bb.y+bb.height/2-H*frac;await scrollTo(s,Math.max(0,y),frames)};
const tap=async(s,loc,act,o={})=>{const hl=await box(loc);await still(s,{hl,tap:true,...o});if(act)await act();else await loc.click();await p.waitForTimeout(o.wait||900);await still(s,{after:true})};
const type=async(s,loc,txt,step=1)=>{await loc.focus();const fsx=[];let cur='';for(let i=0;i<txt.length;i++){cur+=txt[i];await loc.fill(cur);if(i%step==0||i==txt.length-1){const f=await snap();fsx.push(f,f,f)}}await seq(s,fsx)};
// s02 home
await p.goto(B+'/');await p.waitForTimeout(2500);
await still('s02');await scrollTo('s02',1500,180);await still('s02');await scrollTo('s02',0,40);
// s03 menu
await tap('s03',p.locator('#burger'),null,{wait:900});
// s04
const cat=p.locator('#mnav a[href="/prezenty-ze-zdjeciem"]').first();
await still('s04',{hl:await box(p.locator('#mnav a[href="/gotowe-prezenty"]').first())});
await tap('s04',cat,async()=>{await cat.click();await p.waitForLoadState('load');await p.waitForTimeout(1800)},{wait:300});
// s05 category scroll
const card=p.locator('a.pc[href="/niesmiertelnik"]').first();
const cy=(await sy())+(await card.boundingBox()).y;
await scrollTo('s05',cy+1400,210);await still('s05');
// s06 back to card
await scrollTo('s06',Math.max(0,cy-120),75);await still('s06');
await tap('s06',card.locator('img').first(),async()=>{await card.click();await p.waitForLoadState('load');await p.waitForTimeout(2000)},{wait:300});
// s07 gallery
await still('s07');
console.log('next count',await p.locator('[aria-label*="astępne"]').count(), await p.evaluate(()=>[...document.querySelectorAll('button[aria-label]')].map(b=>b.getAttribute('aria-label')).join('|')));
const nx=p.locator('[aria-label*="astępne"]').first();
try{for(let i=0;i<2;i++)await tap('s07',nx,null,{wait:900});}catch(e){console.log('nx',e.message)}
// s08 variant
const v=p.locator('button',{hasText:'Srebrny z łańcuszkiem'}).first();
console.log('variant tag', await v.evaluate(e=>e.outerHTML.slice(0,200)));
await center('s08',v,60,.55);await still('s08');await tap('s08',v,null,{wait:900});
// s09 text
const t=p.locator('#txt').first();await center('s09',t,40,.6);await tap('s09',t,async()=>{await t.focus()},{wait:300});
await type('s09',t,'Kochanemu Tacie');await p.evaluate(()=>document.activeElement.blur());
await scrollTo('s09',0,50);await still('s09',{hl:await box(p.locator('[aria-label^="Podgląd:"]').first()),noTap:true});
// s10 photo
const ph=p.locator('label:has(#photo)');await center('s10',ph,50,.5);
await tap('s10',ph,async()=>{await p.setInputFiles('#photo','/tmp/rs/zdjecie-rodzice.jpg')},{wait:1200});
console.log('photoName',await p.locator('#photoName').textContent());
// s11 later
const lt=p.locator('label:has(#later)');await still('s11',{hl:await box(lt)});
// s12 add
const add=p.locator('#add');await center('s12',add,40,.6);await tap('s12',add,null,{wait:1500});
// s13 cart
await still('s13');const toCo=p.locator('#toCo');await tap('s13',toCo,null,{wait:1500});
fs.writeFileSync('/tmp/rs/dom-co.txt',await p.evaluate(()=>document.body.innerText));
// s14 checkout
const em=p.locator('#em');await center('s14',em,30,.35);
await type('s14',em,'jan.kowalski@przyklad.pl',3);await type('s14',p.locator('#cName'),'Jan Kowalski',2);await type('s14',p.locator('#cTel'),'600 100 200',2);
const pk=p.locator('label:has(input[name=d])').first();console.log('pk',(await pk.textContent()).trim().slice(0,80));
await center('s14',pk,50,.45);await tap('s14',pk,null,{wait:900});
const lk=p.locator('#lk');if(await lk.isVisible()){await center('s14',lk,30,.5);await type('s14',lk,'CHO01M',1);}
// s15
const tos=p.locator('label:has(#tos)').first();await center('s15',tos,60,.5);await tap('s15',tos,null,{wait:700});const pers=p.locator('label:has(#pers)').first();await tap('s15',pers,null,{wait:700});
const pay=p.locator('#pay');await center('s15',pay,40,.6);await still('s15',{hl:await box(pay)});
fs.writeFileSync('/tmp/rs/manifest.json',JSON.stringify(M));console.log('frames',n);
await b.close();})();
