# Workflow JSON Analysis Guide

## ComfyUI Workflow Formats

ComfyUI uses two JSON formats. Understanding both is key to analyzing and fixing workflows.

---

## Format 1: API Format (Execution Format)

Used by the `/prompt` API endpoint. Each node is keyed by its string ID.

```json
{
  "3": {
    "class_type": "KSampler",
    "inputs": {
      "seed": 42,
      "steps": 20,
      "cfg": 7.0,
      "sampler_name": "euler",
      "scheduler": "normal",
      "denoise": 1.0,
      "model": ["4", 0],
      "positive": ["6", 0],
      "negative": ["7", 0],
      "latent_image": ["5", 0]
    }
  },
  "4": {
    "class_type": "CheckpointLoaderSimple",
    "inputs": {
      "ckpt_name": "v1-5-pruned-emaonly.safetensors"
    }
  }
}
```

**Connection format:** `["node_id", output_index]` — refers to output slot of another node.

---

## Format 2: UI Format (Graph Format)

Saved from the web UI via Save/Export. Includes visual layout data.

```json
{
  "last_node_id": 9,
  "last_link_id": 9,
  "nodes": [
    {
      "id": 4,
      "type": "CheckpointLoaderSimple",
      "pos": [26, 474],
      "size": {"0": 315, "1": 98},
      "flags": {},
      "order": 0,
      "mode": 0,
      "outputs": [
        {"name": "MODEL", "type": "MODEL", "links": [1], "slot_index": 0},
        {"name": "CLIP", "type": "CLIP", "links": [3, 5], "slot_index": 1},
        {"name": "VAE", "type": "VAE", "links": [8], "slot_index": 2}
      ],
      "inputs": [],
      "widgets_values": ["v1-5-pruned-emaonly.safetensors"]
    }
  ],
  "links": [
    [1, 4, 0, 3, 0, "MODEL"]
  ],
  "groups": [],
  "config": {},
  "extra": {},
  "version": 0.4
}
```

**Link format:** `[link_id, from_node_id, from_slot, to_node_id, to_slot, type]`

---

## How to Analyze a Workflow

### Step 1: Identify the Format

- Has top-level string keys ("3", "4", "5") with `class_type`? → **API format**
- Has `nodes` array and `links` array? → **UI format**
- Has both? Some files embed both (image metadata contains API format in `prompt` field)

### Step 2: Map the Node Chain

Build a dependency graph by following connections:

```
For API format:
- Find ["node_id", slot] references in each node's inputs
- Trace from SaveImage/PreviewImage backward to find the full chain

For UI format:
- Use the links array to map connections
- Each link: [id, source_node, source_slot, target_node, target_slot, type]
```

### Step 3: Identify Key Components

Look for these node types and their settings:

| What to Find | Node class_type |
|--------------|----------------|
| Model being used | `CheckpointLoaderSimple`, `UNETLoader` |
| Text encoders | `CLIPLoader`, `DualCLIPLoader`, `TripleCLIPLoader` |
| VAE | `VAELoader` (or from checkpoint) |
| Positive prompt | `CLIPTextEncode` connected to positive input |
| Negative prompt | `CLIPTextEncode` connected to negative input |
| Resolution | `EmptyLatentImage`, `EmptySD3LatentImage`, `EmptyWanLatentVideo` |
| Sampling settings | `KSampler`, `KSamplerAdvanced`, `SamplerCustomAdvanced` |
| LoRAs | `LoraLoader`, `LoraLoaderModelOnly` |
| ControlNets | `ControlNetLoader`, `ControlNetApplyAdvanced` |
| Output | `SaveImage`, `PreviewImage`, `VHS_VideoCombine` |

### Step 4: Check for Issues

Common problems to look for:

| Issue | What to Check |
|-------|--------------|
| Missing model files | Check `ckpt_name`, `unet_name` — do these files exist? |
| Wrong model for architecture | SD1.5 checkpoint with EmptySD3LatentImage = wrong |
| CFG too high/low | Flux should be 1.0 (use FluxGuidance), SD 5-8, SDXL 5-8 |
| Wrong resolution | SD1.5: 512x512, SDXL: 1024x1024, Flux: ~1MP |
| Missing FluxGuidance | Flux workflows need FluxGuidance node, not KSampler CFG |
| Wrong latent node | Flux/SD3 need `EmptySD3LatentImage`, WAN needs `EmptyWanLatentVideo` |
| Missing custom nodes | Nodes with unknown `class_type` = custom node not installed |
| Disconnected nodes | Nodes with no connections (orphaned) |

---

## Suggesting Improvements Based on Output Quality

### Image is blurry or lacks detail
- Increase `steps` (try 30-40)
- Increase resolution
- Try a different sampler: `dpmpp_2m` with `karras` scheduler
- Add detail-oriented terms to prompt

### Image doesn't match prompt
- Increase `cfg` (for SD/SDXL) or `guidance` (for Flux via FluxGuidance)
- Make prompt more specific and descriptive
- For Flux: use natural language, not tags
- Check that positive/negative aren't swapped

### Image has artifacts or noise
- Decrease `cfg` (too high causes artifacts)
- Increase `steps`
- Try `euler` sampler instead of ancestral samplers
- Check VAE — try a different one

### Colors are washed out or oversaturated
- Adjust CFG (lower for washed out, higher for oversaturated... or vice versa)
- Check VAE — some VAEs produce different color profiles
- For SDXL: try the dedicated SDXL VAE

### Video has flickering or temporal inconsistency
- Increase steps
- Lower CFG
- Use `euler` sampler (more consistent for video)
- Ensure frame count follows model requirements (e.g., 16n+1 for WAN)

### Faces/hands look distorted
- Use a face-fix LoRA or ADetailer custom node
- For img2img: use a higher denoise (0.4-0.6) on face region
- Consider using ControlNet with a reference face

---

## Reading Workflow from Generated Images

ComfyUI embeds workflow data in PNG metadata:

```bash
# Extract metadata from a ComfyUI-generated PNG
python3 -c "
from PIL import Image
import json
img = Image.open('ComfyUI_00001_.png')
if 'prompt' in img.info:
    print(json.dumps(json.loads(img.info['prompt']), indent=2))
if 'workflow' in img.info:
    print(json.dumps(json.loads(img.info['workflow']), indent=2))
"
```

Or simply drag the image into the ComfyUI web UI to load its workflow.

**Note:** JPEG and WebP may not preserve metadata. Always save as PNG for workflow embedding.

---

## Adapting Workflows Between Models

### SD1.5 → SDXL
- Change checkpoint to SDXL model
- Change resolution: 512x512 → 1024x1024
- Adjust CFG: typically lower for SDXL (5-7 vs 7-11)
- LoRAs must be SDXL-compatible

### SDXL → Flux
- Replace `CheckpointLoaderSimple` with `UNETLoader` + `DualCLIPLoader` + `VAELoader`
- Replace `EmptyLatentImage` with `EmptySD3LatentImage`
- Add `FluxGuidance` node (set guidance 3.5)
- Set KSampler `cfg` to 1.0
- Change sampler to `euler`, scheduler to `simple`
- Rewrite prompts as natural language (remove tags/weights)
- Remove or empty negative prompt

### Any Image Model → WAN/LTX Video
- Replace latent node with `EmptyWanLatentVideo` / LTX equivalent
- Add frame count and ensure it meets requirements
- Add `VHS_VideoCombine` at the end
- Lower CFG (video models prefer 3-7)
- Change text encoder to model-specific one (UMT5 for WAN, T5 for LTX)
