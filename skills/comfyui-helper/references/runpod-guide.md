# RunPod Guide — SSH, Model Installation, Pod Management

## Connecting to RunPod

### SSH Connection

RunPod provides SSH access to your pod. The connection details are in the pod's "Connect" tab.

```bash
# Basic SSH connection
ssh root@<pod-ip> -p <port> -i ~/.ssh/id_rsa

# Or using the RunPod SSH proxy
ssh <pod-id>@ssh.runpod.io -i ~/.ssh/id_rsa

# Example with specific port
ssh root@194.68.245.138 -p 22135 -i ~/.ssh/id_ed25519
```

**First-time setup:**
1. Add your SSH public key in RunPod dashboard → Settings → SSH Keys
2. Note the pod's SSH connection string from the "Connect" tab
3. Test connection: `ssh root@<ip> -p <port>`

### Storing Connection in Config

After connecting, the skill saves details to `.comfyui-helper/config.json`:
```json
{
  "environment": "runpod",
  "ssh_host": "194.68.245.138",
  "ssh_port": 22135,
  "ssh_user": "root",
  "ssh_key": "~/.ssh/id_ed25519",
  "comfyui_path": "/workspace/ComfyUI",
  "pod_id": "abc123xyz"
}
```

---

## RunPod ComfyUI Directory Structure

Most RunPod ComfyUI templates use:

```
/workspace/
└── ComfyUI/
    ├── models/
    │   ├── checkpoints/
    │   ├── diffusion_models/
    │   ├── loras/
    │   ├── vae/
    │   ├── text_encoders/
    │   ├── clip/
    │   ├── clip_vision/
    │   ├── controlnet/
    │   ├── upscale_models/
    │   └── embeddings/
    ├── custom_nodes/
    ├── input/
    ├── output/
    └── ...
```

**Important:** `/workspace/` persists across pod restarts ONLY if you have a network volume attached. Without it, all data is lost on stop.

---

## Installing Models via SSH

### Download from HuggingFace

```bash
# Navigate to the correct model folder
cd /workspace/ComfyUI/models/diffusion_models/

# Download Flux Dev (fp8 — recommended for most RunPod GPUs)
wget -q --show-progress https://huggingface.co/Comfy-Org/flux1-dev/resolve/main/flux1-dev-fp8_e4m3fn.safetensors

# Download using huggingface-cli (if installed)
pip install -U huggingface-hub
huggingface-cli download black-forest-labs/FLUX.1-dev flux1-dev.safetensors \
  --local-dir /workspace/ComfyUI/models/diffusion_models/

# Download text encoders
cd /workspace/ComfyUI/models/text_encoders/
wget https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors
wget https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors

# Download VAE
cd /workspace/ComfyUI/models/vae/
wget https://huggingface.co/black-forest-labs/FLUX.1-dev/resolve/main/ae.safetensors
```

### Download from CivitAI

```bash
# LoRAs from CivitAI
cd /workspace/ComfyUI/models/loras/
wget -O "lora_name.safetensors" "https://civitai.com/api/download/models/<version_id>"

# If CivitAI requires API key:
wget --header="Authorization: Bearer YOUR_API_KEY" \
  -O "lora_name.safetensors" \
  "https://civitai.com/api/download/models/<version_id>"
```

### Download WAN 2.1 Models

```bash
# WAN 2.1 T2V 14B (ComfyUI repackaged)
cd /workspace/ComfyUI/models/diffusion_models/
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/diffusion_models/wan2.1_t2v_14B_bf16.safetensors

# Text encoder
cd /workspace/ComfyUI/models/text_encoders/
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp16.safetensors

# VAE
cd /workspace/ComfyUI/models/vae/
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors
```

### Download LTX Video

```bash
cd /workspace/ComfyUI/models/diffusion_models/
# Check latest version at https://huggingface.co/Lightricks/LTX-Video
wget https://huggingface.co/Lightricks/LTX-Video/resolve/main/ltx-video-2-0-v0.9.5.safetensors
```

---

## Installing Custom Nodes

### Via ComfyUI Manager (Recommended)
1. Open ComfyUI web UI
2. Click "Manager" button
3. Search for the node pack
4. Click "Install"
5. Restart ComfyUI

### Via SSH (Manual)
```bash
cd /workspace/ComfyUI/custom_nodes/

# Install ComfyUI Manager (if not present)
git clone https://github.com/ltdrdata/ComfyUI-Manager.git

# Install VideoHelperSuite (required for video output)
git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git
cd ComfyUI-VideoHelperSuite && pip install -r requirements.txt && cd ..

# Install LTX Video nodes
git clone https://github.com/Lightricks/ComfyUI-LTXVideo.git
cd ComfyUI-LTXVideo && pip install -r requirements.txt && cd ..

# Restart ComfyUI after installing custom nodes
```

### Restarting ComfyUI on RunPod
```bash
# Find the ComfyUI process
ps aux | grep main.py

# Kill it
pkill -f "python.*main.py"

# Restart (common RunPod startup command)
cd /workspace/ComfyUI
python main.py --listen 0.0.0.0 --port 8188 &

# Or with low VRAM options
python main.py --listen 0.0.0.0 --port 8188 --lowvram &
```

---

## Checking GPU Status

```bash
# Check GPU memory usage
nvidia-smi

# Watch GPU usage in real-time (updates every 2 seconds)
watch -n 2 nvidia-smi

# Check available disk space (important for model downloads)
df -h /workspace

# Check model folder sizes
du -sh /workspace/ComfyUI/models/*/
```

---

## Accessing ComfyUI Web UI from RunPod

### Method 1: RunPod Proxy (Recommended)
- Go to your pod in RunPod dashboard
- Click "Connect" → "HTTP Service [8188]"
- This opens ComfyUI in your browser through RunPod's proxy

### Method 2: SSH Tunnel
```bash
# Create SSH tunnel from your local machine
ssh -L 8188:localhost:8188 root@<pod-ip> -p <port> -i ~/.ssh/id_rsa

# Now access ComfyUI at http://localhost:8188
```

---

## Common RunPod Issues

| Issue | Fix |
|-------|-----|
| Models disappear after restart | Ensure network volume is attached |
| "Out of memory" | Use fp8 models, add `--lowvram` flag |
| Can't access web UI | Check if ComfyUI is running, use RunPod proxy |
| Slow model downloads | Use `aria2c` for faster parallel downloads |
| Custom nodes missing after restart | Network volume should include `custom_nodes/` |
| pip install fails | Try `pip install --no-cache-dir -r requirements.txt` |

### Using aria2c for Faster Downloads

```bash
# Install aria2
apt-get update && apt-get install -y aria2

# Download with multiple connections (much faster)
aria2c -x 16 -s 16 -d /workspace/ComfyUI/models/diffusion_models/ \
  "https://huggingface.co/Comfy-Org/flux1-dev/resolve/main/flux1-dev-fp8_e4m3fn.safetensors"
```

---

## Transferring Files To/From RunPod

### Upload files to pod
```bash
# From your Mac
scp -P <port> -i ~/.ssh/id_rsa local_file.safetensors \
  root@<pod-ip>:/workspace/ComfyUI/models/loras/
```

### Download files from pod
```bash
# Get generated outputs
scp -P <port> -i ~/.ssh/id_rsa \
  root@<pod-ip>:/workspace/ComfyUI/output/* ./my-outputs/
```
