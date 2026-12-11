const { chromium } = require('playwright');
const fs=require('fs');
const css=`@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf);font-weight:800}
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf);font-weight:600}
html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:I;color:#fff}
.box{position:absolute;left:70px;right:70px;text-shadow:0 3px 18px rgba(0,0,0,.65)}
.big{font-weight:800;font-size:92px;line-height:1.02;letter-spacing:-1.5px}
.mid{font-weight:800;font-size:66px;line-height:1.06}
.sm{font-weight:600;font-size:40px;line-height:1.25;margin-top:22px;opacity:.95}
.pill{display:inline-block;background:#E85D24;padding:10px 22px;border-radius:14px;font-weight:800;font-size:38px;text-shadow:none;margin-bottom:22px}
.grad{position:absolute;left:0;right:0;height:760px}
.top{top:0;background:linear-gradient(rgba(0,0,0,.6),transparent)}
.bot{bottom:0;background:linear-gradient(transparent,rgba(0,0,0,.72))}
.cmy{display:flex;gap:10px;margin-top:28px}.cmy i{width:70px;height:12px;border-radius:6px}`;
const cmy='<div class="cmy"><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFE600"></i></div>';
const S={
 '1':`<div class="grad top"></div><div class="box" style="top:190px"><div class="big">Malujesz?<br>Ten obraz sprzedasz tylko raz.</div>${cmy}</div>`,
 '2':`<div class="grad bot"></div><div class="box" style="bottom:300px"><div class="mid">Jego reprodukcje mogą sprzedawać się latami.</div><div class="sm">Pracownia AiPrints · Chorzów</div></div>`,
 '3':`<div class="grad bot"></div><div class="box" style="bottom:300px"><div class="pill">Sony a7R V · 61 Mpx</div><div class="mid">Światło spolaryzowane – bez odblasków na farbie</div></div>`,
 '4':`<div class="grad bot"></div><div class="box" style="bottom:300px"><div class="mid">Kolor ustawiony przy oryginale</div><div class="sm">skalibrowany monitor EIZO · wydruk próbny</div></div>`,
 '5':`<div class="grad bot"></div><div class="box" style="bottom:300px"><div class="pill">giclée · 12 tuszy</div><div class="mid">Druk pigmentowy na płótnie albo papierze bawełnianym</div></div>`,
 'end':`<div style="position:absolute;inset:0;background:rgba(10,10,12,.72)"></div>
 <div class="box" style="top:330px;text-align:center"><img src="file://${__dirname}/logo-white.svg" style="width:560px"><div style="display:flex;justify-content:center">${cmy}</div>
 <div class="big" style="margin-top:120px;font-size:84px">Reprodukcja obrazu</div><div class="big" style="font-size:150px;color:#E85D24;margin-top:10px">od 49 zł</div>
 <div class="sm" style="font-size:46px;margin-top:40px">plik TIFF 16 bit + wydruk na płótnie lub papierze</div>
 <div class="sm" style="font-size:52px;margin-top:120px;font-weight:800">aiprints.pl/reprodukcja-obrazu</div><div class="sm">ul. Okrężna 98B, Chorzów</div></div>`};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [k,v] of Object.entries(S)){fs.writeFileSync(__dirname+'/t.html',`<style>${css}</style>${v}`);await p.goto('file://'+__dirname+'/t.html');await p.waitForTimeout(300);await p.screenshot({path:__dirname+'/ov-'+k+'.png',omitBackground:true});}
await b.close();})();
