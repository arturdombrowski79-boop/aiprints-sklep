globalThis.CTX = {
 gift:['standing on a light oak sideboard in a cosy, bright Scandinavian living room, a wrapped gift box and a small plant softly blurred behind','held in a woman\'s hands, close-up, showing the details of the material and the personalisation'],
 biz:['in a modern bright beauty salon reception or small office, placed or mounted exactly where it is used, no people','close-up detail of the edge, material and finish of the product, macro lens'],
 big:['mounted on the wall exactly where such a print is used, wide realistic shot, no people','close-up detail of the print surface and edge, showing print sharpness and material texture'],
 foto:['framed or laid out on a photographer\'s light wooden desk next to a camera, soft window light','close-up of the paper texture and print detail at a low angle, macro lens'],
 mem:['in a calm, respectful setting on a stone surface with a white candle and a few white flowers, soft overcast light, no people','close-up detail of the engraving and material, soft light']};
globalThis.KEEP = 'Use the exact product from the reference image: same shape, proportions, colours, text, photo and engraving - do not redraw or change them. ';
globalThis.prompts = (name, kind, noref) => { const k = noref ? '' : KEEP; const [ctx, det] = CTX[kind]; return {
  packshot: k + `Professional e-commerce packshot of the product (${name}) on a seamless very light grey background, soft even studio light, gentle natural shadow, product centred and fully visible, sharp focus, no other objects, no added text.`,
  wnetrze: k + `Realistic lifestyle photo of the product (${name}) ${ctx}. Natural daylight, shallow depth of field, photorealistic, no added text.`,
  detal: k + `Realistic photo: ${det}. The product is ${name}. Photorealistic, shallow depth of field, no added text.`}; };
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
globalThis.submit = async (wf) => t.page.evaluate(async (wf) => { const r = await fetch('/prompt',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:wf,client_id:'aiprints-ujecia'})}); return [r.status, (await r.text()).slice(0,300)]; }, wf);
const B = [["krysztal-zdjecie", "Kryształ 3D ze zdjęciem", "gift", 0], ["krysztal-slub", "Kryształ 3D z datą ślubu", "gift", 0], ["krysztal-pupil", "Kryształ 3D z pupilem", "gift", 0], ["statuetka-krysztal", "Statuetka kryształowa z grawerem", "biz", 0], ["medale-grawer", "Medale z grawerem", "biz", 0], ["zawieszka-krysztal-choinka", "Kryształowa zawieszka z imieniem", "gift", 0], ["wizytowki-metalowe", "Wizytówki metalowe z grawerem", "biz", 0], ["otwieracz-karta", "Otwieracz-karta z grawerem", "gift", 0], ["moneta-pamiatkowa", "Moneta pamiątkowa z grawerem", "gift", 0], ["niesmiertelnik", "Nieśmiertelnik ze zdjęciem", "gift", 0], ["naszyjnik-grawer", "Naszyjnik stalowy z grawerem", "gift", 0], ["bransoletka-stal", "Bransoletka stalowa z grawerem", "gift", 0], ["kubek-termiczny-grawer", "Kubek termiczny z grawerem", "gift", 0], ["dlugopis-led-grawer", "Długopis podświetlany LED z grawerem", "gift", 1], ["podkladki-zestaw", "Podkładki pod kubki z grawerem, 4 szt.", "gift", 0], ["lampka-led-grawer", "Lampka LED z grawerem na pleksi", "gift", 0], ["stojak-akryl-nadruk", "Stojak akrylowy z nadrukiem – menu, cennik, logo", "biz", 1], ["cenowki-akryl", "Cenówki akrylowe z nadrukiem – 10 sztuk", "biz", 1], ["litofania-lampka", "Lampka litofania 3D ze zdjęciem", "gift", 0], ["pieczatki-firmowe", "Pieczątki firmowe, imienne i okrągłe", "biz", 0], ["tablica-suchoscieralna-nadruk", "Tablica suchościeralna 90×60 z nadrukiem – planer, grafik, logo", "biz", 0], ["plakat-w-ramie-owz", "Plakat w ramie zatrzaskowej (antyrama aluminiowa)", "big", 0], ["logo-lustro", "Logo ze złotego lustra dla salonu", "biz", 0], ["wizytownik-lustro", "Wizytownik z plexi lustrzanej", "biz", 0]];
let ok=0, err=[];
for (const [slug,name,kind,noref] of B) { const P = prompts(name, kind, noref); let i=0;
  for (const shot of ['packshot','wnetrze','detal']) { const r = await submit(fluxWf(slug, shot, P[shot], noref, 7000+(i++))); if (r[0]==200 && !r[1].includes('"node_errors": {"')) ok++; else err.push(slug+':'+shot+':'+r[1]); } }
console.log('queued', ok, 'errors', JSON.stringify(err).slice(0,800));
// 6.12 00:31 – poprawka: bez polskich nazw w promptach (model pisał zniekształcony napis na produkcie),
// + "Do not add any text…"; noref = opis po angielsku (EN); kryształy pominięte (mają nowe zdjęcia krysztal-wz-*).
