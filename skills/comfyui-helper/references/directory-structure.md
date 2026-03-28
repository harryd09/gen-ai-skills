# ComfyUI Directory Structure

## Standalone Installer Layout (Windows)

The ComfyUI standalone/portable installer creates this structure:

```
ComfyUI_windows_portable/
├── ComfyUI/
│   ├── main.py                        # Entry point
│   ├── server.py                      # Web server
│   ├── nodes.py                       # Built-in node definitions
│   ├── comfy/                         # Core library
│   ├── comfy_extras/                  # Additional built-in nodes
│   ├── custom_nodes/                  # User-installed custom nodes
│   │   └── ComfyUI-Manager/          # Install this first!
│   ├── models/                        # All model files
│   │   ├── checkpoints/               # Full models (SD1.5, SDXL)
│   │   ├── diffusion_models/          # Standalone DiT/UNet (Flux, WAN, LTX)
│   │   ├── unet/                      # Alias for diffusion_models
│   │   ├── loras/                     # LoRA/LyCORIS adapters
│   │   ├── vae/                       # VAE models
│   │   ├── clip/                      # CLIP text encoders
│   │   ├── text_encoders/             # T5, CLIP standalone encoders
│   │   ├── clip_vision/               # CLIP vision models (IP-Adapter, Redux)
│   │   ├── controlnet/                # ControlNet models
│   │   ├── upscale_models/            # ESRGAN, RealESRGAN, SwinIR
│   │   ├── embeddings/                # Textual inversion embeddings
│   │   ├── style_models/              # Style/Redux adapters
│   │   ├── hypernetworks/             # Hypernetworks (legacy)
│   │   ├── gligen/                    # GLIGEN models
│   │   ├── configs/                   # Model config YAML files
│   │   └── LLM/                       # Large language models (Qwen2-VL etc.)
│   ├── input/                         # Input images for workflows
│   ├── output/                        # Generated output images/videos
│   ├── temp/                          # Temporary preview files
│   └── web/                           # Frontend web UI
├── python_embeded/                    # Bundled Python environment
├── run_nvidia_gpu.bat                 # Launch script (NVIDIA)
├── run_cpu.bat                        # Launch script (CPU)
└── extra_model_paths.yaml.example     # Example shared model config
```

## Desktop App Layout (macOS/Windows/Linux)

The ComfyUI Desktop app (Electron-based) uses system app data:

```
# macOS
~/Library/Application Support/ComfyUI/

# Windows
C:\Users\<user>\AppData\Roaming\ComfyUI\

# Linux
~/.config/ComfyUI/

# Internal structure:
├── user/
│   ├── default/
│   │   ├── workflows/                 # Saved workflows
│   │   └── comfyui_settings.json      # User settings
│   └── extra_model_paths.yaml         # Custom model paths
├── custom_nodes/
├── models/                            # Same subfolder structure
├── input/
├── output/
└── temp/
```

## Model Folder Reference

| Folder | What Goes Here | File Types |
|--------|---------------|------------|
| `checkpoints/` | Full checkpoint models (UNet + CLIP + VAE bundled) — SD1.5, SDXL | `.safetensors`, `.ckpt` |
| `diffusion_models/` | Standalone diffusion models — Flux, WAN 2.1, LTX Video, SD3 | `.safetensors` |
| `unet/` | Alias for `diffusion_models/` — same purpose | `.safetensors` |
| `loras/` | LoRA, LyCORIS, LoHa, LoKr adapters | `.safetensors` |
| `vae/` | Standalone VAE models | `.safetensors`, `.pt` |
| `clip/` | CLIP text encoder models | `.safetensors` |
| `text_encoders/` | Standalone text encoders (T5-XXL, CLIP-L, UMT5) | `.safetensors` |
| `clip_vision/` | CLIP vision encoders (for IP-Adapter, Redux, I2V) | `.safetensors` |
| `controlnet/` | ControlNet and T2I-Adapter models | `.safetensors`, `.pth` |
| `upscale_models/` | AI upscaler models (ESRGAN, RealESRGAN, SwinIR) | `.pth`, `.safetensors` |
| `embeddings/` | Textual inversion embeddings | `.safetensors`, `.pt`, `.bin` |
| `style_models/` | Style adapters (Flux Redux) | `.safetensors` |
| `LLM/` | Large language models (Qwen2-VL) | directory or `.gguf` |
| `configs/` | Model configuration YAML files | `.yaml` |

## extra_model_paths.yaml

This file lets ComfyUI find models in additional directories (e.g., shared with A1111/Forge, or on another drive).

**Location:** Place in the ComfyUI root directory or in `user/` for Desktop app.

### Example Configuration

```yaml
# Share models with A1111/Forge
a111:
    base_path: D:\stable-diffusion-webui\
    checkpoints: models/Stable-diffusion
    vae: models/VAE
    loras: |
        models/Lora
        models/LyCORIS
    upscale_models: |
        models/ESRGAN
        models/RealESRGAN
    embeddings: embeddings
    controlnet: models/ControlNet

# Models on a NAS or external drive
external:
    base_path: E:\AI-Models\
    checkpoints: checkpoints
    loras: loras
    vae: vae
    diffusion_models: diffusion_models
    text_encoders: text_encoders
    clip_vision: clip_vision
```

### Key Rules
- Multiple named sections allowed (each is a search path set)
- `base_path` is optional; without it, each entry must be an absolute path
- Multiple paths per model type: use YAML multiline (`|`)
- ComfyUI searches ALL paths (built-in `models/` + all extra paths)
- Changes require a ComfyUI restart to take effect
- Models from all paths appear in node dropdowns

## RunPod ComfyUI Layout

RunPod ComfyUI templates typically use:

```
/workspace/ComfyUI/
├── models/
│   ├── checkpoints/
│   ├── diffusion_models/
│   ├── loras/
│   ├── vae/
│   ├── text_encoders/
│   └── ... (same structure)
├── custom_nodes/
├── input/
├── output/
└── ...
```

The workspace persists across pod restarts if using a network volume.
Models should be downloaded to `/workspace/ComfyUI/models/` subdirectories.
