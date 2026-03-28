# ComfyUI Troubleshooting Guide

## Startup & Connection Issues

| Problem | Cause | Fix |
|---------|-------|-----|
| ComfyUI won't start | Missing dependencies | Run `pip install -r requirements.txt` in ComfyUI folder |
| "Address already in use" | Port 8188 occupied | Kill the other process or use `--port 8189` |
| Can't access from other machine | Listening on localhost only | Add `--listen 0.0.0.0` to launch command |
| Blank white page | Browser cache issue | Hard refresh (Ctrl+Shift+R), clear cache |
| "CUDA out of memory" on start | Models auto-loading | Use `--lowvram` or `--novram` flag |

---

## Model Loading Errors

| Problem | Cause | Fix |
|---------|-------|-----|
| Model not in dropdown | File in wrong folder | Check correct `models/` subfolder (see directory-structure.md) |
| Model not in dropdown | ComfyUI needs restart | Restart ComfyUI after adding new models |
| "Failed to load checkpoint" | Corrupted download | Re-download the file, check file size matches expected |
| "Missing keys" error | Wrong model type for node | Use correct loader (e.g., UNETLoader for Flux, not CheckpointLoaderSimple) |
| "Unexpected key" | Model format mismatch | Check if model is safetensors vs ckpt, diffusers vs single-file |
| fp8 model errors | Unsupported dtype | Update ComfyUI, check GPU supports fp8 (RTX 40xx) |

---

## Generation Errors

| Problem | Cause | Fix |
|---------|-------|-----|
| "CUDA out of memory" | Model + latent too large | Use fp8 model, lower resolution, add `--lowvram` flag |
| Black image output | VAE issue or wrong settings | Try different VAE, check VAE connection, try `--fp16-vae` |
| Solid color output | Wrong latent dimensions | Use correct latent node for model (EmptySD3LatentImage for Flux) |
| NaN values / error | Numerical instability | Try `--force-fp32` or different scheduler |
| Very slow generation | CPU fallback | Check CUDA is available: `python -c "import torch; print(torch.cuda.is_available())"` |
| "Prompt outputs failed" | Node error in chain | Check ComfyUI console for detailed error message |

---

## Node & Workflow Errors

| Problem | Cause | Fix |
|---------|-------|-----|
| "Node type not found" | Missing custom node | Install via ComfyUI Manager or git clone |
| Red node in UI | Node has an error | Check console output, verify all inputs are connected |
| "Required input missing" | Disconnected input | Connect all required (non-optional) inputs |
| Type mismatch | Wrong output connected to input | Only connect matching types (purple→purple, etc.) |
| Workflow won't load | Incompatible version | Update ComfyUI, install missing nodes via Manager |
| Infinite loop | Circular connections | Break the cycle — nodes can't feed back into themselves |

---

## Custom Node Issues

| Problem | Cause | Fix |
|---------|-------|-----|
| Manager not showing | Not installed | `cd custom_nodes && git clone https://github.com/ltdrdata/ComfyUI-Manager.git` |
| Custom node install fails | Missing Python deps | Check `requirements.txt` in the node's folder, install manually |
| "Import error" for node | Python dependency conflict | Try `pip install --force-reinstall <package>` |
| Node installed but not appearing | Needs restart | Restart ComfyUI completely |
| Multiple nodes conflicting | Incompatible node packs | Disable one via Manager, check for known conflicts |

---

## Quality Issues & Fixes

### Images

| Problem | Likely Cause | Adjustment |
|---------|-------------|------------|
| Blurry / soft | Not enough steps | Increase steps (25→40) |
| Doesn't match prompt | CFG too low | Increase CFG (SD: 7→9, Flux: guidance 3.5→5.0) |
| Artifacts / noise | CFG too high | Decrease CFG (SD: 12→7, Flux: guidance 5→3.5) |
| Oversaturated colors | VAE or CFG issue | Try different VAE, lower CFG |
| Washed out | CFG too low or wrong VAE | Increase CFG slightly, check VAE |
| Wrong aspect ratio | Resolution mismatch | Use model-appropriate resolution presets |
| Duplicate subjects | Prompt confusion | Simplify prompt, be specific about composition |
| Bad anatomy | Model limitation | Use LoRA for specific subjects, try img2img refinement |
| Watermarks in output | Training data leakage | Add "watermark" to negative prompt |

### Videos

| Problem | Likely Cause | Adjustment |
|---------|-------------|------------|
| Flickering | Low steps or wrong sampler | More steps (25→35), use euler sampler |
| No motion | Prompt doesn't describe motion | Add action words: "walking", "flowing", "moving" |
| Morphing / distortion | CFG too high | Lower CFG (7→4 for video) |
| Short clip | Frame count too low | Increase frames (33→65) |
| Low resolution | Wrong resolution preset | Check model supports desired resolution |
| Audio missing | ComfyUI doesn't generate audio | Video is silent; add audio separately |

---

## VRAM Management

### Checking VRAM Usage
```bash
# On Windows (PowerShell)
nvidia-smi

# On RunPod/Linux
nvidia-smi
watch -n 2 nvidia-smi
```

### VRAM Saving Strategies (Ordered by Impact)

1. **Use fp8 quantized models** — Cuts VRAM nearly in half
   - `flux1-dev-fp8_e4m3fn.safetensors` instead of `flux1-dev.safetensors`
   - `t5xxl_fp8_e4m3fn.safetensors` instead of `t5xxl_fp16.safetensors`

2. **Launch with `--lowvram`** — Aggressive model offloading to RAM
   ```
   python main.py --lowvram
   ```

3. **Lower resolution** — Latent size scales with resolution
   - 1024x1024 → 768x768 saves significant VRAM

4. **Reduce batch size** — Generate one image at a time

5. **Use tiled VAE** — `VAEDecodeTiled` instead of `VAEDecode`

6. **Free VRAM between runs** — Use the API endpoint:
   ```
   POST http://localhost:8188/free
   {"unload_models": true, "free_memory": true}
   ```

### VRAM Requirements by Model

| Model | fp16 VRAM | fp8 VRAM | With --lowvram |
|-------|-----------|----------|----------------|
| SD 1.5 | ~4GB | N/A | ~2GB |
| SDXL | ~8GB | ~5GB | ~4GB |
| Flux Dev | ~24GB | ~12GB | ~8GB |
| Flux Schnell | ~24GB | ~12GB | ~8GB |
| WAN 2.1 14B | ~28GB | ~14GB | ~10GB |
| WAN 2.1 1.3B | ~6GB | ~4GB | ~3GB |
| LTX Video | ~12GB | ~8GB | ~6GB |

---

## File & Path Issues

| Problem | Cause | Fix |
|---------|-------|-----|
| Output images not saving | Permissions or disk full | Check `output/` folder permissions, check disk space |
| Can't load input images | File not in `input/` folder | Copy images to ComfyUI's `input/` directory |
| extra_model_paths.yaml not working | Syntax error or wrong path | Validate YAML syntax, use absolute paths, restart ComfyUI |
| Models on external drive not found | Drive letter changed | Update paths in extra_model_paths.yaml |

---

## Getting More Help

1. **ComfyUI Console** — Always check the terminal/console running ComfyUI for detailed error messages
2. **ComfyUI Manager** — Use "Install Missing Custom Nodes" to auto-detect and install missing nodes
3. **ComfyUI GitHub Issues** — `https://github.com/comfy-org/ComfyUI/issues`
4. **Reddit r/comfyui** — Community help and workflow sharing
5. **ComfyUI Discord** — Real-time community support
