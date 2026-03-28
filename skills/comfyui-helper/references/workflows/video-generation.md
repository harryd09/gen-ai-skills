# Video Generation Workflows

## LTX Video 2.3

### Requirements
- **Model:** LTX Video 2.3 DiT in `diffusion_models/`
- **Text Encoder:** T5-XXL in `text_encoders/`
- **VAE:** LTX Video VAE in `vae/`
- **Custom Nodes:** `ComfyUI-LTXVideo`, `ComfyUI-VideoHelperSuite`

### Text-to-Video Workflow

```
Node chain:
1. Load Diffusion Model (ltx-video model, dtype: default or bf16)
2. CLIPLoader (T5-XXL encoder)
3. CLIPTextEncode [positive] → "A cat playing with a ball in a garden"
4. CLIPTextEncode [negative] → "blurry, low quality, watermark"
5. LTXVConditioning or EmptyLatentImage (set resolution + frames)
6. KSampler or LTXVSampler
   - steps: 20-30
   - cfg: 3.0-5.0
   - sampler: euler
   - scheduler: simple or normal
7. VAEDecode (with LTX VAE)
8. VHS_VideoCombine (output as mp4, frame_rate: 24)
```

**Recommended settings:**
| Parameter | Value |
|-----------|-------|
| Resolution | 768x512 or 512x768 |
| Frames | 97 or 121 |
| Steps | 25 |
| CFG | 3.5 |
| Sampler | euler |
| Scheduler | simple |
| Frame rate | 24 fps |

### Image-to-Video Workflow

```
Node chain:
1. Load Diffusion Model (ltx-video model)
2. CLIPLoader (T5-XXL)
3. LoadImage (reference image)
4. CLIPTextEncode [positive] → describe desired motion
5. LTXVImgToVideoConditioning (image + latent setup)
6. KSampler (steps: 25, cfg: 3.5)
7. VAEDecode
8. VHS_VideoCombine
```

### Tips for LTX Video
- Use descriptive prompts focusing on motion and scene
- Lower CFG (2.5-4.0) tends to produce more natural motion
- The model works best at 24fps
- Check community workflows at `https://huggingface.co/RuneXX/LTX-2.3-Workflows`

---

## WAN 2.1

### Requirements
- **Model:** WAN 2.1 DiT (T2V or I2V variant) in `diffusion_models/`
- **Text Encoder:** UMT5-XXL in `text_encoders/`
- **VAE:** WAN 2.1 VAE in `vae/`
- **CLIP Vision (I2V only):** CLIP vision model in `clip_vision/`
- **Custom Nodes:** `ComfyUI-VideoHelperSuite`

### Text-to-Video (14B) Workflow

```
Node chain:
1. UNETLoader / Load Diffusion Model
   - model: wan2.1_t2v_14B (or fp8 quantized version)
   - weight_dtype: default (or fp8_e4m3fn for low VRAM)

2. CLIPLoader
   - model: umt5_xxl (fp16 or fp8)
   - type: wan (if type selector exists)

3. VAELoader
   - model: wan_2.1_vae

4. CLIPTextEncode [positive]
   - "A drone flying over a mountain range at sunset, cinematic lighting"

5. CLIPTextEncode [negative]
   - "blurry, distorted, low quality, static"

6. EmptyWanLatentVideo
   - width: 832 (for 480p) or 1280 (for 720p)
   - height: 480 (for 480p) or 720 (for 720p)
   - length: 49 (must be 16n+1: 33, 49, 65, 81)
   - batch_size: 1

7. KSampler
   - seed: random
   - steps: 25-30
   - cfg: 5.0-7.0
   - sampler_name: euler
   - scheduler: normal
   - denoise: 1.0
   - Connect: model → [1], positive → [4], negative → [5], latent_image → [6]

8. VAEDecode
   - samples: from KSampler
   - vae: from VAELoader

9. VHS_VideoCombine
   - images: from VAEDecode
   - frame_rate: 16 or 24
   - format: video/h264-mp4
```

### Text-to-Video (1.3B Lightweight)

Same workflow as 14B but:
- Use `wan2.1_t2v_1.3B` model
- Lower VRAM requirement (~6-8GB)
- Quality is lower but good for testing
- CFG: 5.0-6.0

### Image-to-Video (14B) Workflow

```
Node chain:
1. UNETLoader (wan2.1_i2v_14B_720P or 480P)
2. CLIPLoader (umt5_xxl)
3. VAELoader (wan_2.1_vae)
4. CLIPVisionLoader (CLIP vision model)

5. LoadImage (reference image to animate)

6. CLIPTextEncode [positive]
   - Describe the desired motion: "The person slowly turns their head and smiles"

7. CLIPTextEncode [negative]
   - "blurry, distorted, morphing, low quality"

8. CLIPVisionEncode
   - image: from LoadImage
   - clip_vision: from CLIPVisionLoader

9. WanImageToVideo
   - Combines: positive conditioning, image conditioning, empty latent
   - width/height: match image aspect ratio
   - length: 49 (16n+1)

10. KSampler
    - steps: 25
    - cfg: 3.0-5.0 (lower than T2V)
    - sampler: euler
    - scheduler: normal

11. VAEDecode → VHS_VideoCombine
```

### WAN 2.1 Settings Reference

| Parameter | T2V 14B | T2V 1.3B | I2V 14B | I2V 1.3B |
|-----------|---------|----------|---------|----------|
| Steps | 25-30 | 20-25 | 25-30 | 20-25 |
| CFG | 5.0-7.0 | 5.0-6.0 | 3.0-5.0 | 3.0-5.0 |
| Sampler | euler | euler | euler | euler |
| Scheduler | normal | normal | normal | normal |
| Resolution | 832x480 / 1280x720 | 832x480 | 832x480 / 1280x720 | 832x480 |
| Frame count | 33-81 (16n+1) | 33-49 | 33-81 (16n+1) | 33-49 |
| Frame rate | 16-24 fps | 16-24 fps | 16-24 fps | 16-24 fps |

### WAN 2.1 Tips
- Frame count MUST follow `16n + 1` rule (17, 33, 49, 65, 81, 97)
- 14B model produces significantly better results than 1.3B
- Use fp8 quantized models if VRAM is limited (< 24GB)
- For I2V, input image resolution affects output quality
- The UMT5 text encoder can be loaded in fp8 to save ~5GB VRAM
- Camera motion LoRAs are available for WAN 2.1 to control camera movement
- `ComfyUI-VideoHelperSuite` is essential for video output (mp4, gif, webm)

---

## Video Output Node (VHS_VideoCombine)

This node from `ComfyUI-VideoHelperSuite` combines frames into video:

| Parameter | Options |
|-----------|---------|
| frame_rate | 16, 24, 30 (24 is most common) |
| format | `video/h264-mp4`, `video/webm`, `image/gif`, `image/webp` |
| save_output | true (saves to output/) |
| pingpong | false (true loops back and forth) |

---

## Troubleshooting Video Generation

| Issue | Likely Cause | Fix |
|-------|-------------|-----|
| Out of memory | Model too large | Use fp8 model, reduce resolution/frames |
| Static/no motion | CFG too high or prompt too vague | Lower CFG, add motion-specific prompts |
| Flickering | Too few steps or wrong sampler | Increase steps to 30+, try euler |
| Distorted faces | Model limitation | Use I2V with a clear face reference |
| No video output | Missing VideoHelperSuite | Install `ComfyUI-VideoHelperSuite` via Manager |
| Wrong frame count | Not 16n+1 | Use 33, 49, 65, or 81 frames |
