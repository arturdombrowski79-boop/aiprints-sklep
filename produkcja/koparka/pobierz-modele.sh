#!/bin/bash
# Modele pod sklep (10.12.2026) – Apache 2.0
M=~/ComfyUI/models
get(){ mkdir -p "$M/$3"; curl -sSL -C - --retry 5 -o "$M/$3/$(basename $2)" "https://huggingface.co/$1/resolve/main/$2" && echo "OK $2" || echo "BLAD $2"; }
W=Comfy-Org/Wan-2.2; Z=Comfy-Org/Z-Image-Turbo
get $W split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors diffusion_models
get $W split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors diffusion_models
get $W split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors loras
get $W split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors loras
get $W split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors text_encoders
get $W split_files/vae/wan_2.1_vae.safetensors vae
get $W split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors diffusion_models
get $W split_files/vae/wan2.2_vae.safetensors vae
get $Z split_files/diffusion_models/z_image_turbo_bf16.safetensors diffusion_models
get $Z split_files/text_encoders/qwen_3_4b.safetensors text_encoders
get $Z split_files/vae/ae.safetensors vae
echo KONIEC
