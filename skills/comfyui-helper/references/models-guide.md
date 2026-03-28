# Models Guide — Downloads, Placement, and Nodes

## Video Generation Models

### LTX Video 2.3

**Type:** Video DiT (Diffusion Transformer)
**Developer:** Lightricks
**Use cases:** Text-to-video, image-to-video

| Component | File | Size | Folder | Download |
|-----------|------|------|--------|----------|
| DiT Model | `ltx-video-2-0-v0.9.5.safetensors` (or latest 2.3) | ~10GB | `diffusion_models/` | `https://huggingface.co/Lightricks/LTX-Video` |
| Text Encoder | T5-XXL (shared with Flux) | ~9.5GB fp16 / ~4.9GB fp8 | `text_encoders/` | `https://huggingface.co/comfyanonymous/flux_text_encoders` |
| VAE | LTX Video VAE | ~200MB | `vae/` | Included in Lightricks repo |

**Custom nodes required:** `ComfyUI-LTXVideo` (install via ComfyUI Manager)

**Key nodes:**
- `LTXVLoader` or `UNETLoader` — Load the LTX Video model
- `CLIPLoader` — Load T5-XXL text encoder
- `LTXVConditioning` — Set video resolution and frame count
- `LTXVSampler` or `KSampler` — Sample the video
- `VAEDecode` — Decode latent to frames

**Community workflows:** `https://huggingface.co/RuneXX/LTX-2.3-Workflows`

---

### WAN 2.1

**Type:** Video DiT
**Developer:** Alibaba (Wan-AI)
**Use cases:** Text-to-video, image-to-video

| Variant | Parameters | VRAM (fp16) | VRAM (fp8) |
|---------|-----------|-------------|------------|
| WAN 2.1 T2V 14B | 14B | ~24GB+ | ~12GB |
| WAN 2.1 T2V 1.3B | 1.3B | ~6-8GB | ~4GB |
| WAN 2.1 I2V 14B | 14B | ~24GB+ | ~12GB |
| WAN 2.1 I2V 1.3B | 1.3B | ~6-8GB | ~4GB |

| Component | File | Folder | Download |
|-----------|------|--------|----------|
| DiT (T2V 14B) | `wan2.1_t2v_14B_bf16.safetensors` | `diffusion_models/` | `https://huggingface.co/Wan-AI/Wan2.1-T2V-14B` |
| DiT (T2V 1.3B) | `wan2.1_t2v_1.3B.safetensors` | `diffusion_models/` | `https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B` |
| DiT (I2V 14B) | `wan2.1_i2v_14B_720P.safetensors` | `diffusion_models/` | `https://huggingface.co/Wan-AI/Wan2.1-I2V-14B-720P` |
| DiT (I2V 1.3B) | `wan2.1_i2v_480P_1.3B.safetensors` | `diffusion_models/` | `https://huggingface.co/Wan-AI/Wan2.1-I2V-1.3B-480P` |
| Text Encoder | `umt5_xxl_fp16.safetensors` | `text_encoders/` | `https://huggingface.co/Wan-AI/Wan2.1-T2V-14B` (in files) |
| VAE | `wan_2.1_vae.safetensors` | `vae/` | Same repo |
| CLIP Vision (I2V) | CLIP vision model | `clip_vision/` | Same repo |

**Repackaged for ComfyUI:** `https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged` (ready-to-use files)

**Key nodes (built-in):**
- `UNETLoader` / `Load Diffusion Model` — Load WAN model
- `CLIPLoader` — Load UMT5-XXL text encoder
- `VAELoader` — Load WAN VAE
- `CLIPVisionLoader` — Load CLIP vision (I2V only)
- `CLIPTextEncode` — Encode text prompts
- `CLIPVisionEncode` — Encode reference image (I2V only)
- `EmptyWanLatentVideo` — Create empty latent video (set resolution, frame count)
- `WanImageToVideo` — Image conditioning for I2V
- `KSampler` — Run sampling
- `VAEDecode` — Decode to frames

**Required custom nodes:**
- `ComfyUI-VideoHelperSuite` — For video output (mp4, gif)

**Frame count rule:** Must be `16n + 1` (e.g., 33, 49, 65, 81)

---

## Image Generation Models

### Flux.1

**Type:** Image DiT (Diffusion Transformer)
**Developer:** Black Forest Labs
**Architecture:** Dual text encoder (CLIP-L + T5-XXL), 16-channel latent

| Variant | License | Steps | Quality | Speed |
|---------|---------|-------|---------|-------|
| Flux.1 Dev | Non-commercial | 20-30 | High | Medium |
| Flux.1 Schnell | Apache 2.0 | 4 | Good | Fast |
| Flux Fill | Open weights | 20-28 | High | Medium |
| Flux Kontext | Open weights | 20-28 | High | Medium |
| Flux Redux | Open weights | 20-30 | High | Medium |

| Component | File | Size | Folder | Download |
|-----------|------|------|--------|----------|
| Flux Dev | `flux1-dev.safetensors` | ~23GB (fp16) | `diffusion_models/` | `https://huggingface.co/black-forest-labs/FLUX.1-dev` |
| Flux Dev fp8 | `flux1-dev-fp8_e4m3fn.safetensors` | ~11.5GB | `diffusion_models/` | Same or `Comfy-Org/flux1-dev` |
| Flux Schnell | `flux1-schnell.safetensors` | ~23GB | `diffusion_models/` | `https://huggingface.co/black-forest-labs/FLUX.1-schnell` |
| Flux Fill | `flux1-fill-dev.safetensors` | ~23GB | `diffusion_models/` | `https://huggingface.co/black-forest-labs/FLUX.1-Fill-dev` |
| Flux Kontext | `flux1-kontext-dev.safetensors` | ~23GB | `diffusion_models/` | `https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev` |
| CLIP-L | `clip_l.safetensors` | ~250MB | `text_encoders/` | `https://huggingface.co/comfyanonymous/flux_text_encoders` |
| T5-XXL fp16 | `t5xxl_fp16.safetensors` | ~9.5GB | `text_encoders/` | Same |
| T5-XXL fp8 | `t5xxl_fp8_e4m3fn.safetensors` | ~4.9GB | `text_encoders/` | Same |
| VAE | `ae.safetensors` | ~335MB | `vae/` | BFL repo or Comfy-Org |
| Redux adapter | `flux1-redux-dev.safetensors` | ~500MB | `style_models/` | `https://huggingface.co/black-forest-labs/FLUX.1-Redux-dev` |
| SigLIP (for Redux) | `sigclip_vision_patch14_384.safetensors` | ~900MB | `clip_vision/` | Comfy-Org |

**Key nodes:**
- `UNETLoader` — Load Flux model (set `weight_dtype` to `fp8_e4m3fn` for quantized)
- `DualCLIPLoader` — Load CLIP-L + T5-XXL (set type to `flux`)
- `CLIPTextEncode` — Encode prompt (use natural language, not tags)
- `FluxGuidance` — Set guidance value (typically 3.5)
- `EmptySD3LatentImage` — Create 16-channel latent (Flux uses SD3 latent format)
- `KSampler` — Sample (cfg: 1.0, use FluxGuidance instead)
- `VAEDecode` — Decode with Flux VAE (`ae.safetensors`)
- `InpaintModelConditioning` — For Flux Fill inpainting
- `StyleModelApply` + `LoadStyleModel` — For Flux Redux

**Important Flux notes:**
- Set KSampler `cfg` to `1.0` — use `FluxGuidance` node for actual guidance
- Negative prompts have minimal effect, usually left empty
- Natural language prompts work best (not tag-style)
- Resolution ~1 megapixel (1024x1024, 1280x768, 768x1280)
- fp8 models recommended for < 24GB VRAM

---

### SDXL

**Type:** Image UNet
**Developer:** Stability AI
**Architecture:** Single checkpoint (UNet + CLIP + VAE bundled)

| Component | File | Size | Folder | Download |
|-----------|------|------|--------|----------|
| SDXL Base | `sd_xl_base_1.0.safetensors` | ~6.9GB | `checkpoints/` | `https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0` |
| SDXL Refiner | `sd_xl_refiner_1.0.safetensors` | ~6.2GB | `checkpoints/` | Same repo |
| SDXL VAE | `sdxl_vae.safetensors` | ~335MB | `vae/` | Optional (bundled in checkpoint) |

**Key nodes:**
- `CheckpointLoaderSimple` — Load SDXL (outputs MODEL + CLIP + VAE)
- `CLIPTextEncode` — Encode prompts (supports weighting `(word:1.2)`)
- `EmptyLatentImage` — 1024x1024 default resolution
- `KSampler` — Standard sampler (cfg: 5-8, euler/dpmpp_2m, karras)
- `VAEDecode` — Decode to image

---

## Image Editing Models

### Flux Kontext / Klein

**Purpose:** Text-guided image editing ("change the hat to red", "make it winter")
- Load with `UNETLoader`
- Provide source image + text instruction describing the edit
- Uses the same CLIP-L + T5-XXL text encoders as Flux Dev

### Qwen2-VL (Image Understanding)

**Type:** Vision-Language Model (not a generator)
**Purpose:** Image captioning, analysis, prompt generation

| Variant | Parameters | VRAM |
|---------|-----------|------|
| Qwen2-VL-2B | 2B | ~4GB |
| Qwen2-VL-7B | 7B | ~14GB |
| Qwen2.5-VL-7B | 7B | ~14GB |

**Download:** `https://huggingface.co/Qwen/Qwen2-VL-7B-Instruct`
**Placement:** `ComfyUI/models/LLM/` or custom path
**Custom nodes:** `ComfyUI-Qwen2-VL` (or similar LLM integration)

**Use in workflows:**
- Analyze an image and generate detailed description
- Feed description into Flux/SDXL as prompt for re-generation
- Analyze image issues for troubleshooting

---

## LoRA Downloads

LoRAs are small adapter models that fine-tune generation style/content.

**Where to find LoRAs:**
- CivitAI: `https://civitai.com/` — Largest collection, filter by model type
- HuggingFace: Various creators publish LoRAs

**Placement:** Always in `ComfyUI/models/loras/`

**Loading in ComfyUI:**
- `LoraLoader` node — Connects between model loader and sampler
- Set `strength_model` and `strength_clip` (typically 0.5-1.0)
- Can chain multiple LoRAs

**CivitAI download tip:** Use the direct download URL:
```
https://civitai.com/api/download/models/{model_version_id}
```

---

## Model Download Commands

### For RunPod (SSH):
```bash
# Download to correct folder
cd /workspace/ComfyUI/models/diffusion_models/
wget https://huggingface.co/black-forest-labs/FLUX.1-dev/resolve/main/flux1-dev.safetensors

# For HuggingFace files requiring auth:
huggingface-cli download black-forest-labs/FLUX.1-dev flux1-dev.safetensors --local-dir .

# For CivitAI:
wget -O model_name.safetensors "https://civitai.com/api/download/models/XXXXXX"
```

### For Local (Windows):
- Open browser and download from HuggingFace/CivitAI
- Move file to `D:\ComfyUI_windows_portable\ComfyUI\models\<folder>\`
- Or use PowerShell: `Invoke-WebRequest -Uri "URL" -OutFile "path\model.safetensors"`
