
globalThis.CTX = {
 gift:['standing on a light oak sideboard in a cosy bright Scandinavian living room, a wrapped gift box softly blurred behind','held in a woman\'s hands'],
 biz:['standing on a white reception counter of a modern bright beauty salon','held in a hand'],
 big:['mounted on the wall of a bright modern room above a sofa','seen at an angle from close by on the wall'],
 foto:['on a photographer\'s light wooden desk next to a camera, soft window light','held in hands at a low angle'],
 mem:['on a stone surface with a white candle and a few white flowers, soft overcast light, calm and respectful','held gently in hands, soft light']};
globalThis.KEEP = 'Use the exact product from the reference image: same shape, proportions, colours, text, photo and engraving - do not redraw or change them. ';
globalThis.EN = {'dlugopis-led-grawer':'a slim black metal ballpoint pen whose laser-engraved logo on the barrel glows with blue LED light',
 'stojak-akryl-nadruk':'a clear acrylic L-shaped sign holder (A5 size) with a printed beauty-salon price list behind the acrylic',
 'cenowki-akryl':'a set of small clear acrylic price tag blocks with simple printed prices, on a shop shelf'};
globalThis.prompts = (slug, kind, noref) => { const k = noref ? `The product: ${EN[slug]}. ` : KEEP; const [ctx, det] = CTX[kind]; const nt=' Do not add any text, letters, labels or logos that are not already on the product.';
 return { packshot: k + 'Professional e-commerce packshot of this product on a seamless very light grey background, soft even studio light, gentle natural shadow, product centred and fully visible, sharp focus, no other objects.'+nt,
  wnetrze: k + `Realistic lifestyle photo: the product ${ctx}. The product is the clear hero in the foreground, sharp, filling about half of the frame and fully visible; background softly blurred. Natural daylight, photorealistic.`+nt,
  detal: k + `Realistic close-up photo, three-quarter view from a low angle: the product ${det}. The whole product is visible and fills most of the frame, showing the material, edges and personalisation in sharp detail; soft blurred background. Photorealistic.`+nt}; };
globalThis.fluxWf = (slug, shot, text, noref, seed) => {
  const w = {
   unet:{class_type:'UNETLoader',inputs:{unet_name:'flux2_dev_fp8mixed.safetensors',weight_dtype:'default'}},
   clip:{class_type:'CLIPLoader',inputs:{clip_name:'mistral_3_small_flux2_fp8.safetensors',type:'flux2'}},
   vae:{class_type:'VAELoader',inputs:{vae_name:'flux2-vae-dev.safetensors'}},
   txt:{class_type:'CLIPTextEncode',inputs:{clip:['clip',0],text}},
   fg:{class_type:'FluxGuidance',inputs:{conditioning:['txt',0],guidance:4}},
   guider:{class_type:'BasicGuider',inputs:{model:['unet',0],conditioning:[noref?'fg':'ref0',0]}},
   noise:{class_type:'RandomNoise',inputs:{noise_seed:seed}},
   samp:{class_type:'KSamplerSelect',inputs:{sampler_name:'euler'}},
   sca:{class_type:'SamplerCustomAdvanced',inputs:{noise:['noise',0],guider:['guider',0],sampler:['samp',0],sigmas:['sched',0],latent_image:['lat',0]}},
   dec:{class_type:'VAEDecode',inputs:{samples:['sca',0],vae:['vae',0]}},
   save:{class_type:'SaveImage',inputs:{images:['dec',0],filename_prefix:`ujecia/${slug}__${shot}`}}};
  if (noref) { w.sched={class_type:'Flux2Scheduler',inputs:{steps:20,width:1152,height:864}}; w.lat={class_type:'EmptyFlux2LatentImage',inputs:{width:1152,height:864,batch_size:1}}; }
  else { Object.assign(w,{
   load0:{class_type:'LoadImage',inputs:{image:`ujecia/u_${slug}.jpg`}},
   scale0:{class_type:'ImageScaleToTotalPixels',inputs:{image:['load0',0],upscale_method:'lanczos',megapixels:1,resolution_steps:16}},
   enc0:{class_type:'VAEEncode',inputs:{pixels:['scale0',0],vae:['vae',0]}},
   ref0:{class_type:'ReferenceLatent',inputs:{conditioning:['fg',0],latent:['enc0',0]}},
   size:{class_type:'GetImageSize',inputs:{image:['scale0',0]}},
   sched:{class_type:'Flux2Scheduler',inputs:{steps:20,width:['size',0],height:['size',1]}},
   lat:{class_type:'EmptyFlux2LatentImage',inputs:{width:['size',0],height:['size',1],batch_size:1}}}); }
  return w; };
globalThis.wanWf = (slug, img, text, seed) => ({
 unet:{class_type:'UNETLoader',inputs:{unet_name:'wan2.2_ti2v_5B_fp16.safetensors',weight_dtype:'default'}},
 clip:{class_type:'CLIPLoader',inputs:{clip_name:'umt5_xxl_fp8_e4m3fn_scaled.safetensors',type:'wan'}},
 vae:{class_type:'VAELoader',inputs:{vae_name:'wan2.2_vae.safetensors'}},
 ms:{class_type:'ModelSamplingSD3',inputs:{model:['unet',0],shift:8}},
 pos:{class_type:'CLIPTextEncode',inputs:{clip:['clip',0],text}},
 neg:{class_type:'CLIPTextEncode',inputs:{clip:['clip',0],text:'blurry, distorted, deformed product, changing text, morphing, warping, extra objects, people, low quality, flicker, watermark'}},
 img:{class_type:'LoadImage',inputs:{image:img}},
 lat:{class_type:'Wan22ImageToVideoLatent',inputs:{vae:['vae',0],start_image:['img',0],width:1024,height:768,length:73,batch_size:1}},
 ks:{class_type:'KSampler',inputs:{model:['ms',0],positive:['pos',0],negative:['neg',0],latent_image:['lat',0],seed,steps:20,cfg:5,sampler_name:'uni_pc',scheduler:'simple',denoise:1}},
 dec:{class_type:'VAEDecode',inputs:{samples:['ks',0],vae:['vae',0]}},
 cv:{class_type:'CreateVideo',inputs:{images:['dec',0],fps:24}},
 sv:{class_type:'SaveVideo',inputs:{video:['cv',0],filename_prefix:`video/ujecia/${slug}`,format:'auto',codec:'auto'}}});
globalThis.ANIM = 'Slow smooth camera push-in and slight orbit around the product, soft studio light gently sweeping across it with subtle reflections. The product stays perfectly unchanged and sharp, all text and engraving stay exactly the same. Static product, only the camera and light move.';
globalThis.submit = async (wf) => t.page.evaluate(async (wf) => { const r = await fetch('/prompt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:wf,client_id:'aiprints-ujecia'})}); return [r.status, (await r.text()).slice(0,200)]; }, wf);
const B = [["zawieszka-krysztal-choinka", "", "gift", 0], ["wizytowki-metalowe", "", "biz", 0], ["otwieracz-karta", "", "gift", 0], ["moneta-pamiatkowa", "", "gift", 0], ["niesmiertelnik", "", "gift", 0], ["naszyjnik-grawer", "", "gift", 0], ["bransoletka-stal", "", "gift", 0], ["kubek-termiczny-grawer", "", "gift", 0], ["dlugopis-led-grawer", "", "gift", 1], ["podkladki-zestaw", "", "gift", 0], ["lampka-led-grawer", "", "gift", 0], ["stojak-akryl-nadruk", "", "biz", 1], ["cenowki-akryl", "", "biz", 1], ["litofania-lampka", "", "gift", 0], ["pieczatki-firmowe", "", "biz", 0], ["tablica-suchoscieralna-nadruk", "", "biz", 0], ["plakat-w-ramie-owz", "", "big", 0], ["logo-lustro", "", "biz", 0], ["wizytownik-lustro", "", "biz", 0], ["kapibary-mikolaj-zawieszki", "", "gift", 0], ["piernikowy-domek-zawieszka", "", "gift", 0], ["bombka-azurowa-3d", "", "gift", 0], ["kotek-figurka-3d", "", "gift", 0], ["wazek-gietki-3d", "", "gift", 0], ["doniczka-zaba-3d", "", "gift", 0], ["ozdoby-choinkowe-3d-4", "", "gift", 0], ["platki-sniegu-3d-20", "", "gift", 0], ["taca-swiateczna-3d", "", "gift", 0], ["robot-przegubowy-3d", "", "gift", 0], ["infinity-cube-3d", "", "gift", 0], ["stojak-na-telefon-3d", "", "gift", 0], ["pojemnik-na-dlugopisy-3d", "", "gift", 0], ["nawijak-na-kable-3d", "", "gift", 0], ["fototapeta", "", "big", 0], ["plakat-mapa-2d", "", "big", 0], ["akryl-polaroid", "", "gift", 0], ["swieca-szklo-imie", "", "gift", 0], ["lupek-zdjecie", "", "gift", 0], ["puzzle-akryl-serce", "", "gift", 0], ["fotopanel-aluminium", "", "big", 0], ["mapa-nieba", "", "big", 0], ["obraz-plotno", "", "big", 0], ["akryl-nasza-data", "", "gift", 0], ["puzzle-zdjecie", "", "gift", 0], ["poduszka-zdjecie", "", "gift", 0], ["brelok-akryl-zdjecie", "", "gift", 0], ["akryl-bilet", "", "gift", 0], ["okladka-magazynu", "", "gift", 0], ["zdjecie-na-drewnie", "", "gift", 0]];
let ok=0, err=[]; const t0=Date.now();
for (const s of ['statuetka-krysztal','medale-grawer','zawieszka-krysztal-choinka']) { const r=await submit(wanWf(s,`ujecia/p_${s}.png`,ANIM,11)); r[0]==200?ok++:err.push(s+':anim:'+r[1]); }
for (const [slug,name,kind,noref] of B) { const P = prompts(slug, kind, noref);
  for (const [i,shot] of ['packshot','wnetrze','detal'].entries()) { if (slug=='zawieszka-krysztal-choinka' && shot=='packshot') continue; const r = await submit(fluxWf(slug, shot, P[shot], noref, 7100+i)); r[0]==200?ok++:err.push(slug+':'+shot+':'+r[1]); } }
console.log('queued', ok, 'err', JSON.stringify(err).slice(0,600), Date.now()-t0);
