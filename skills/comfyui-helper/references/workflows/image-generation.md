# Image Generation & Editing Workflows

## Flux.1 Dev — Text-to-Image (High Quality)

### Requirements
- `flux1-dev.safetensors` (or fp8 version) in `diffusion_models/`
- `clip_l.safetensors` in `text_encoders/`
- `t5xxl_fp16.safetensors` (or fp8) in `text_encoders/`
- `ae.safetensors` in `vae/`

### Workflow

```
Node chain:
1. DualCLIPLoader
   - clip_name1: clip_l.safetensors
   - clip_name2: t5xxl_fp16.safetensors (or fp8)
   - type: flux

2. CLIPTextEncode [positive]
   - text: "A professional photo of a golden retriever sitting in a sunlit meadow,
            shallow depth of field, warm golden hour lighting, shot on Canon EOS R5"
   - clip: from DualCLIPLoader

3. CLIPTextEncode [negative]
   - text: "" (leave empty — Flux ignores negatives)
   - clip: from DualCLIPLoader

4. UNETLoader / Load Diffusion Model
   - unet_name: flux1-dev.safetensors (or fp8)
   - weight_dtype: default (or fp8_e4m3fn)

5. FluxGuidance
   - conditioning: from positive CLIPTextEncode
   - guidance: 3.5 (typical range: 2.5-5.0)

6. EmptySD3LatentImage
   - width: 1024
   - height: 1024
   - batch_size: 1

7. KSampler
   - model: from UNETLoader
   - positive: from FluxGuidance
   - negative: from negative CLIPTextEncode
   - latent_image: from EmptySD3LatentImage
   - seed: random
   - steps: 25
   - cfg: 1.0  ← IMPORTANT: always 1.0, use FluxGuidance instead
   - sampler_name: euler
   - scheduler: simple
   - denoise: 1.0

8. VAEDecode
   - samples: from KSampler
   - vae: from VAELoader (ae.safetensors)

9. SaveImage
   - images: from VAEDecode
   - filename_prefix: "flux_dev"
```

### Flux Dev Settings

| Parameter | Value | Notes |
|-----------|-------|-------|
| Steps | 20-30 | 25 is a good default |
| CFG | 1.0 | Always 1.0 in KSampler |
| FluxGuidance | 3.5 | Range 2.5-5.0. Higher = more prompt adherence |
| Sampler | euler | Best for Flux |
| Scheduler | simple | Or normal |
| Resolution | 1024x1024 | ~1MP total (1280x768, 768x1280 also work) |

---

## Flux.1 Schnell — Fast Generation (4 Steps)

Same workflow as Flux Dev but:
- Model: `flux1-schnell.safetensors`
- Steps: **4** (that's it!)
- FluxGuidance: 3.5
- Everything else identical
- Quality is slightly lower but generation is ~5-7x faster

---

## Flux Fill — Inpainting/Outpainting

### Requirements
- `flux1-fill-dev.safetensors` in `diffusion_models/`
- Same text encoders and VAE as Flux Dev

### Workflow

```
Node chain:
1. DualCLIPLoader (clip_l + t5xxl, type: flux)
2. UNETLoader (flux1-fill-dev)
3. VAELoader (ae.safetensors)

4. LoadImage (the image to edit)
5. LoadImage (or create mask — white = area to fill)

6. CLIPTextEncode [positive]
   - "A beautiful garden with roses" (describe what should fill the masked area)

7. CLIPTextEncode [negative] → "" (empty)

8. InpaintModelConditioning
   - positive: from CLIPTextEncode
   - negative: from negative encode
   - vae: from VAELoader
   - pixels: from LoadImage (source image)
   - mask: from mask image

9. KSampler
   - model: from UNETLoader
   - positive: from InpaintModelConditioning [positive output]
   - negative: from InpaintModelConditioning [negative output]
   - latent_image: from InpaintModelConditioning [latent output]
   - steps: 25, cfg: 1.0, sampler: euler, scheduler: simple

10. VAEDecode → SaveImage
```

---

## Flux Kontext — Text-Guided Image Editing

### Requirements
- `flux1-kontext-dev.safetensors` in `diffusion_models/`
- Same text encoders and VAE as Flux Dev

### Workflow

```
Node chain:
1. DualCLIPLoader (clip_l + t5xxl, type: flux)
2. UNETLoader (flux1-kontext-dev)
3. VAELoader (ae.safetensors)

4. LoadImage (source image to edit)

5. CLIPTextEncode [positive]
   - Describe the edit: "Change the person's shirt color to blue"
   - Or: "Make it a winter scene with snow"

6. VAEEncode (encode source image to latent)
   - pixels: from LoadImage
   - vae: from VAELoader

7. KSampler
   - model: from UNETLoader
   - positive: from CLIPTextEncode (with FluxGuidance)
   - latent_image: from VAEEncode
   - steps: 25, cfg: 1.0, denoise: 0.6-0.9
   - sampler: euler, scheduler: simple

8. VAEDecode → SaveImage
```

**Kontext editing tips:**
- `denoise` controls how much changes: 0.5 = subtle, 0.9 = dramatic
- Be specific about what to change
- Works best for style transfer, object changes, scene modifications
- Does NOT work well for precise spatial edits (use Flux Fill + mask instead)

---

## Flux Redux — Image Variation

### Requirements
- `flux1-dev.safetensors` in `diffusion_models/`
- `flux1-redux-dev.safetensors` in `style_models/`
- SigLIP vision model in `clip_vision/`
- Standard Flux text encoders + VAE

### Workflow

```
Node chain:
1. LoadImage (reference image for style/content)

2. CLIPVisionLoader (SigLIP model)
   → CLIPVisionEncode (image from LoadImage)

3. LoadStyleModel (flux1-redux-dev.safetensors)
   → StyleModelApply
     - conditioning: from CLIPTextEncode (can be empty or descriptive)
     - style_model: from LoadStyleModel
     - clip_vision_output: from CLIPVisionEncode

4. Standard Flux sampling:
   UNETLoader → KSampler → VAEDecode → SaveImage
```

---

## SDXL — Text-to-Image

### Requirements
- `sd_xl_base_1.0.safetensors` in `checkpoints/`

### Workflow

```
Node chain:
1. CheckpointLoaderSimple
   - ckpt_name: sd_xl_base_1.0.safetensors
   - Outputs: MODEL, CLIP, VAE

2. CLIPTextEncode [positive]
   - "masterpiece, best quality, a cyberpunk cityscape at night, neon lights,
      rain-soaked streets, (detailed:1.3), cinematic lighting"
   - clip: from CheckpointLoaderSimple

3. CLIPTextEncode [negative]
   - "worst quality, low quality, blurry, deformed, ugly"
   - clip: from CheckpointLoaderSimple

4. EmptyLatentImage
   - width: 1024
   - height: 1024
   - batch_size: 1

5. KSampler
   - steps: 25-30
   - cfg: 5.0-8.0
   - sampler_name: dpmpp_2m
   - scheduler: karras
   - denoise: 1.0

6. VAEDecode → SaveImage
```

### SDXL Settings

| Parameter | Value | Notes |
|-----------|-------|-------|
| Steps | 25-30 | More steps = more detail |
| CFG | 5.0-8.0 | Higher = more prompt adherence |
| Sampler | dpmpp_2m | or euler_ancestral |
| Scheduler | karras | Best for SDXL |
| Resolution | 1024x1024 | Also: 1152x896, 896x1152, 1216x832 |

### SDXL Prompt Tips
- Supports prompt weighting: `(important word:1.3)` or `(less important:0.7)`
- Quality tags help: `masterpiece, best quality, highly detailed`
- Negative prompts are important for SDXL (unlike Flux)
- Tag-style prompts work well (comma-separated keywords)

---

## Using LoRAs (Any Model)

### Adding a LoRA to a Workflow

Insert a `LoraLoader` node between the model loader and the sampler:

```
CheckpointLoaderSimple → LoraLoader → KSampler
                                    ↓
                         CLIPTextEncode (now uses LoRA-modified CLIP)
```

**LoraLoader settings:**
- `lora_name`: Select the LoRA file from `models/loras/`
- `strength_model`: 0.5-1.0 (how much the LoRA affects the model)
- `strength_clip`: 0.5-1.0 (how much the LoRA affects text encoding)

**Chaining multiple LoRAs:**
```
Model → LoraLoader (style) → LoraLoader (character) → LoraLoader (detail) → KSampler
```

---

## Qwen2-VL — Image Analysis (Not Generation)

### Use Case: Describe an image to craft better prompts

```
1. LoadImage (image to analyze)
2. Qwen2VLLoader (model: Qwen2-VL-7B-Instruct)
3. Qwen2VLRun
   - prompt: "Describe this image in detail for AI image generation.
              Include subject, composition, lighting, colors, style, and mood."
4. Output → text description
5. Feed into CLIPTextEncode for Flux/SDXL pipeline
```

### Use Case: Identify issues in a generated image

```
1. LoadImage (problematic generated image)
2. Qwen2VLRun
   - prompt: "Identify any quality issues in this image such as:
              artifacts, distortions, anatomical errors, inconsistent lighting,
              or composition problems."
3. Use analysis to adjust workflow parameters
```

---

## Common Resolution Presets

| Aspect | Flux/SD3 | SDXL | Use For |
|--------|----------|------|---------|
| 1:1 | 1024x1024 | 1024x1024 | Square, portraits |
| 3:2 | 1216x832 | 1216x832 | Landscape photos |
| 2:3 | 832x1216 | 832x1216 | Portrait photos |
| 16:9 | 1280x720 | 1280x720 | Widescreen |
| 9:16 | 720x1280 | 720x1280 | Phone/vertical |
| 4:3 | 1152x896 | 1152x896 | Classic landscape |
| 3:4 | 896x1152 | 896x1152 | Classic portrait |
