# YouTube Tutorial Summarization

## Overview

This reference guides the skill in fetching and summarizing YouTube ComfyUI tutorials
to help users understand workflows, models, and techniques.

---

## Fetching Video Transcripts

### Method 1: WebFetch on YouTube page

Use `WebFetch` to access the YouTube video page and extract information:

```
WebFetch URL: https://www.youtube.com/watch?v=VIDEO_ID
Prompt: "Extract the full transcript/captions from this video.
         If no transcript, extract the video title, description, and any
         visible text about ComfyUI workflows, models, or settings."
```

### Method 2: Transcript API services

Some transcript services provide clean text:
- `https://www.youtube.com/watch?v=VIDEO_ID` — Try fetching the page directly
- Look for the `timedtext` or captions data in the page source

### Method 3: User-provided notes

If transcript extraction fails:
1. Ask the user to watch key sections
2. Have them paste timestamps + notes
3. Organize and expand on their notes

---

## Summarization Template

When summarizing a ComfyUI tutorial, extract and organize into these sections:

### 1. Video Overview
- **Title:** [video title]
- **Creator:** [channel name]
- **Topic:** [what the tutorial teaches]
- **Difficulty:** Beginner / Intermediate / Advanced
- **Duration:** [length]

### 2. Models Used
List every model mentioned with:
- Model name and variant
- Where to download (HuggingFace link if mentioned)
- Which `models/` subfolder it goes in
- Any quantized versions mentioned

Example:
```
- Flux.1 Dev (fp8) → models/diffusion_models/
  Download: huggingface.co/black-forest-labs/FLUX.1-dev
- T5-XXL (fp8) → models/text_encoders/
  Download: huggingface.co/comfyanonymous/flux_text_encoders
```

### 3. Custom Nodes Required
List any custom node packs mentioned:
- Node pack name
- What it provides
- Install method (ComfyUI Manager or git URL)

### 4. Workflow Steps
Break down the workflow into numbered steps:

```
Step 1: Load the model
  - Node: UNETLoader
  - Model: flux1-dev-fp8_e4m3fn.safetensors
  - Setting: weight_dtype = fp8_e4m3fn

Step 2: Load text encoders
  - Node: DualCLIPLoader
  - clip_name1: clip_l.safetensors
  - clip_name2: t5xxl_fp8_e4m3fn.safetensors
  - type: flux

Step 3: Write the prompt
  - Node: CLIPTextEncode
  - Text: [example prompt from video]

...and so on
```

### 5. Key Settings & Tips
Extract specific numbers and recommendations:
- Steps count
- CFG / guidance value
- Sampler and scheduler
- Resolution
- Any special tricks or tips mentioned

### 6. Troubleshooting Notes
If the creator mentions common issues or fixes:
- List each problem and solution
- Note any VRAM requirements or limitations

---

## Example Summary Output

```
## ComfyUI Tutorial Summary: "Flux Fill Inpainting Guide"

### Overview
- **Creator:** Latent Vision
- **Topic:** Using Flux Fill for inpainting in ComfyUI
- **Difficulty:** Beginner
- **Key Takeaway:** Flux Fill is the best inpainting model available

### Models Needed
1. flux1-fill-dev.safetensors → models/diffusion_models/
2. clip_l.safetensors → models/text_encoders/
3. t5xxl_fp8_e4m3fn.safetensors → models/text_encoders/
4. ae.safetensors → models/vae/

### Custom Nodes
- None required (all nodes are built-in)

### Workflow Steps
1. Load Flux Fill model with UNETLoader
2. Load dual CLIP (clip_l + t5xxl) with DualCLIPLoader, type=flux
3. Load source image with LoadImage
4. Create mask (paint white over area to replace)
5. Encode prompt describing desired fill content
6. Use InpaintModelConditioning to combine image + mask + conditioning
7. KSampler: steps=25, cfg=1.0, euler, simple
8. VAEDecode with ae.safetensors
9. SaveImage

### Key Settings
- CFG must be 1.0 in KSampler (Flux requirement)
- No FluxGuidance needed for Fill variant
- Steps: 25 recommended, 20 minimum
- Resolution: match original image size

### Tips from Creator
- Paint mask slightly larger than the area you want to change
- Descriptive prompts work better than short ones
- Works great for removing objects — just describe what should be there instead
```

---

## Handling Different Tutorial Types

### Workflow walkthrough
Focus on: exact node chain, settings, connections

### Model comparison
Focus on: which models were tested, quality/speed tradeoffs, recommendations

### Custom node showcase
Focus on: what the node does, install instructions, example use cases

### Technique tutorial (ControlNet, LoRA training, etc.)
Focus on: step-by-step process, prerequisites, tips for best results

### Speed/optimization tutorial
Focus on: before/after metrics, settings to change, tradeoffs

---

## After Summarizing

Offer the user these follow-up actions:
1. "Want me to help you set up this workflow?"
2. "Do you have all the models mentioned? I can help download them."
3. "Want me to check if you have the required custom nodes?"
4. "Should I create a simplified version of this workflow?"
