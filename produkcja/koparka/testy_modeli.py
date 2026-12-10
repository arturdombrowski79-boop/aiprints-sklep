import sys, json, time, urllib.request
"""Test modeli na koparce (10.12.2026): Z-Image Turbo, Qwen Image Edit 2511 + Lightning, Wan 2.2 I2V 14B + Lightning.
Uruchomienie z Maca: python3 produkcja/koparka/testy_modeli.py 8182   (port karty). Wyniki: ~/ComfyUI/output/test/ na koparce.
Grafy w tym pliku = wzór do własnych kolejek (te same nazwy plików modeli)."""
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ujecia'))
import kolejka as k
P = sys.argv[1]; k.COMFY = 'http://192.168.55.29:%s' % P
k.upload(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public/img/hf/kubek-termiczny-grawer-1.jpg'), 'test')
IMG = 'ujecia/u_test.jpg'; S = int(time.time())
def L(n, c, i): return {n: {'class_type': c, 'inputs': i}}
z = {}
for d in [L('u','UNETLoader',{'unet_name':'z_image_turbo_bf16.safetensors','weight_dtype':'default'}), L('c','CLIPLoader',{'clip_name':'qwen_3_4b.safetensors','type':'lumina2'}),
          L('v','VAELoader',{'vae_name':'ae.safetensors'}), L('m','ModelSamplingAuraFlow',{'model':['u',0],'shift':3}),
          L('p','CLIPTextEncode',{'clip':['c',0],'text':'Professional e-commerce photo of a white ceramic mug on a light oak table in a bright Scandinavian kitchen, soft daylight, photorealistic'}),
          L('n','ConditioningZeroOut',{'conditioning':['p',0]}), L('l','EmptySD3LatentImage',{'width':1024,'height':1024,'batch_size':1}),
          L('k','KSampler',{'model':['m',0],'seed':S,'steps':8,'cfg':1,'sampler_name':'res_multistep','scheduler':'simple','positive':['p',0],'negative':['n',0],'latent_image':['l',0],'denoise':1}),
          L('d','VAEDecode',{'samples':['k',0],'vae':['v',0]}), L('s','SaveImage',{'images':['d',0],'filename_prefix':'test/zimage'})]: z.update(d)
q = {}
for d in [L('u','UNETLoader',{'unet_name':'qwen_image_edit_2511_int8_convrot.safetensors','weight_dtype':'default'}), L('lo','LoraLoaderModelOnly',{'model':['u',0],'lora_name':'Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors','strength_model':1}),
          L('m','ModelSamplingAuraFlow',{'model':['lo',0],'shift':3.1}), L('c','CLIPLoader',{'clip_name':'qwen_2.5_vl_7b_fp8_scaled.safetensors','type':'qwen_image'}),
          L('v','VAELoader',{'vae_name':'qwen_image_vae.safetensors'}), L('i','LoadImage',{'image':IMG}),
          L('sc','ImageScaleToTotalPixels',{'image':['i',0],'upscale_method':'lanczos','megapixels':1,'resolution_steps':16}),
          L('p','TextEncodeQwenImageEditPlus',{'clip':['c',0],'prompt':'Place this exact product on a light oak table in a bright Scandinavian kitchen, soft daylight. Keep the product, its shape, colours and engraving unchanged.','vae':['v',0],'image1':['sc',0]}),
          L('n','TextEncodeQwenImageEditPlus',{'clip':['c',0],'prompt':'','vae':['v',0],'image1':['sc',0]}),
          L('e','VAEEncode',{'pixels':['sc',0],'vae':['v',0]}),
          L('k','KSampler',{'model':['m',0],'seed':S,'steps':4,'cfg':1,'sampler_name':'euler','scheduler':'simple','positive':['p',0],'negative':['n',0],'latent_image':['e',0],'denoise':1}),
          L('d','VAEDecode',{'samples':['k',0],'vae':['v',0]}), L('s','SaveImage',{'images':['d',0],'filename_prefix':'test/qwenedit'})]: q.update(d)
w = {}
for d in [L('uh','UNETLoader',{'unet_name':'wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors','weight_dtype':'default'}), L('ul','UNETLoader',{'unet_name':'wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors','weight_dtype':'default'}),
          L('lh','LoraLoaderModelOnly',{'model':['uh',0],'lora_name':'wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors','strength_model':1}),
          L('ll','LoraLoaderModelOnly',{'model':['ul',0],'lora_name':'wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors','strength_model':1}),
          L('mh','ModelSamplingSD3',{'model':['lh',0],'shift':5}), L('ml','ModelSamplingSD3',{'model':['ll',0],'shift':5}),
          L('c','CLIPLoader',{'clip_name':'umt5_xxl_fp8_e4m3fn_scaled.safetensors','type':'wan'}), L('v','VAELoader',{'vae_name':'wan_2.1_vae.safetensors'}),
          L('p','CLIPTextEncode',{'clip':['c',0],'text':'Slow smooth camera dolly-in towards the product on the table, soft daylight, the product stays unchanged, photorealistic'}),
          L('n','CLIPTextEncode',{'clip':['c',0],'text':'blurry, distorted text, morphing, low quality'}),
          L('i','LoadImage',{'image':IMG}),
          L('iv','WanImageToVideo',{'positive':['p',0],'negative':['n',0],'vae':['v',0],'width':832,'height':624,'length':49,'batch_size':1,'start_image':['i',0]}),
          L('k1','KSamplerAdvanced',{'model':['mh',0],'add_noise':'enable','noise_seed':S,'steps':4,'cfg':1,'sampler_name':'euler','scheduler':'simple','positive':['iv',0],'negative':['iv',1],'latent_image':['iv',2],'start_at_step':0,'end_at_step':2,'return_with_leftover_noise':'enable'}),
          L('k2','KSamplerAdvanced',{'model':['ml',0],'add_noise':'disable','noise_seed':S,'steps':4,'cfg':1,'sampler_name':'euler','scheduler':'simple','positive':['iv',0],'negative':['iv',1],'latent_image':['k1',0],'start_at_step':2,'end_at_step':4,'return_with_leftover_noise':'disable'}),
          L('d','VAEDecode',{'samples':['k2',0],'vae':['v',0]}), L('s','SaveWEBM',{'images':['d',0],'filename_prefix':'test/wan','codec':'vp9','fps':16,'crf':28})]: w.update(d)
for name, g in [('zimage', z), ('qwenedit', q), ('wan14b', w)]:
    t0 = time.time()
    r = urllib.request.urlopen(urllib.request.Request(k.COMFY + '/prompt', json.dumps({'prompt': g}).encode(), {'Content-Type': 'application/json'}))
    pid = json.load(r)['prompt_id']
    while True:
        h = json.load(urllib.request.urlopen(k.COMFY + '/history/' + pid))
        if pid in h and h[pid].get('status', {}).get('completed') is not None:
            st = h[pid]['status']; break
        time.sleep(5)
    print(name, round(time.time()-t0), 's', st.get('status_str'), [m for m in st.get('messages', []) if m[0]=='execution_error'][:1], flush=True)
