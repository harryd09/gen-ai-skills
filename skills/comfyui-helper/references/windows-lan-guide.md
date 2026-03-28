# Windows LAN Guide — Accessing ComfyUI from Mac

## Overview

When ComfyUI runs on a Windows machine (e.g., with an NVIDIA GPU) and you're on a Mac,
you access it via the local network. The Mac handles Claude Code, the Windows machine
handles the heavy GPU work.

## Setup Checklist

1. Both machines on the same local network (WiFi or Ethernet)
2. Know the Windows machine's local IP address
3. ComfyUI listening on `0.0.0.0` (not just `127.0.0.1`)
4. Windows Firewall allows port 8188

---

## Finding the Windows IP Address

On the Windows machine, open Command Prompt or PowerShell:
```cmd
ipconfig
```
Look for "IPv4 Address" under your active network adapter (e.g., `192.168.1.100`).

---

## Launching ComfyUI for LAN Access

By default, ComfyUI only listens on `localhost`. To access from another machine:

### Standalone Installer
Edit the batch file (e.g., `run_nvidia_gpu.bat`) or create a new one:
```batch
.\python_embeded\python.exe -s ComfyUI\main.py --listen 0.0.0.0 --port 8188
```

### Or run directly:
```cmd
cd D:\ComfyUI_windows_portable
.\python_embeded\python.exe -s ComfyUI\main.py --listen 0.0.0.0
```

### Windows Firewall
If you can't connect, add a firewall rule:
1. Open "Windows Defender Firewall with Advanced Security"
2. Inbound Rules → New Rule
3. Port → TCP → 8188 → Allow the connection
4. Name it "ComfyUI"

---

## Accessing ComfyUI Web UI

From your Mac's browser, navigate to:
```
http://192.168.1.100:8188
```
Replace `192.168.1.100` with your Windows machine's actual IP.

---

## File Access via SMB (Network Shares)

### Setting Up Windows Sharing

1. On Windows, right-click the ComfyUI folder → Properties → Sharing
2. Click "Share" → Add your user or "Everyone" → Set permissions to Read/Write
3. Click "Share"

### Connecting from Mac

**Finder method:**
1. Open Finder
2. Press Cmd+K (or Go → Connect to Server)
3. Enter: `smb://192.168.1.100/ComfyUI` (adjust share name)
4. Enter Windows credentials
5. The share mounts and appears in Finder sidebar

**Terminal method:**
```bash
# Create mount point
mkdir -p /Volumes/ComfyUI

# Mount the share
mount_smbfs //username:password@192.168.1.100/ComfyUI /Volumes/ComfyUI

# Now access files at /Volumes/ComfyUI/
ls /Volumes/ComfyUI/models/
```

### Typical Mounted Paths

Once mounted, your ComfyUI model folders are at:
```
/Volumes/ComfyUI/ComfyUI/models/checkpoints/
/Volumes/ComfyUI/ComfyUI/models/diffusion_models/
/Volumes/ComfyUI/ComfyUI/models/loras/
/Volumes/ComfyUI/ComfyUI/models/vae/
/Volumes/ComfyUI/ComfyUI/models/text_encoders/
...
```

---

## Downloading Models (Windows)

Since the models need to end up on the Windows machine, there are several approaches:

### Option 1: Download directly on Windows
- Open a browser on the Windows machine
- Go to HuggingFace/CivitAI
- Download the file, then move it to the correct `models/` subfolder

### Option 2: Download on Mac, copy via SMB
```bash
# Download on Mac
cd ~/Downloads
wget https://huggingface.co/example/model.safetensors

# Copy to Windows via SMB share
cp model.safetensors /Volumes/ComfyUI/ComfyUI/models/diffusion_models/
```

### Option 3: PowerShell on Windows
```powershell
# Open PowerShell on Windows
cd D:\ComfyUI_windows_portable\ComfyUI\models\diffusion_models

# Download from HuggingFace
Invoke-WebRequest -Uri "https://huggingface.co/Comfy-Org/flux1-dev/resolve/main/flux1-dev-fp8_e4m3fn.safetensors" -OutFile "flux1-dev-fp8_e4m3fn.safetensors"

# For large files, use Start-BitsTransfer (supports resume)
Start-BitsTransfer -Source "https://huggingface.co/..." -Destination "model.safetensors"
```

---

## Reading Workflow JSON Files

To analyze workflows from the Windows machine on your Mac:

### Via SMB
```bash
# Read workflow files from the mounted share
cat "/Volumes/ComfyUI/ComfyUI/output/workflow.json"
```

### Copy to local
```bash
# Copy a workflow to analyze locally
cp "/Volumes/ComfyUI/ComfyUI/user/default/workflows/my_workflow.json" ./
```

---

## Reading Output Images

Generated images are in the `output/` folder:
```bash
# List recent outputs
ls -lt "/Volumes/ComfyUI/ComfyUI/output/" | head -20

# Copy outputs to Mac
cp "/Volumes/ComfyUI/ComfyUI/output/ComfyUI_00001_.png" ~/Desktop/
```

---

## Uploading Input Images

To use images in ComfyUI from your Mac:
```bash
# Copy an image to ComfyUI's input folder
cp ~/Desktop/reference_photo.jpg "/Volumes/ComfyUI/ComfyUI/input/"
```
Then in ComfyUI web UI, the `LoadImage` node can find it in the input folder.

---

## Config Example for Local LAN

`.comfyui-helper/config.json`:
```json
{
  "environment": "local",
  "comfyui_path": "D:\\ComfyUI_windows_portable",
  "windows_ip": "192.168.1.100",
  "comfyui_port": 8188,
  "smb_share": "//192.168.1.100/ComfyUI",
  "smb_mount_point": "/Volumes/ComfyUI",
  "comfyui_url": "http://192.168.1.100:8188"
}
```

---

## Troubleshooting LAN Access

| Issue | Fix |
|-------|-----|
| Can't connect to ComfyUI | Check `--listen 0.0.0.0` flag, Windows Firewall |
| SMB share not visible | Enable File Sharing in Windows settings |
| Slow file transfers | Use Ethernet instead of WiFi, or download directly on Windows |
| ComfyUI shows "localhost only" | Edit the launch batch file to add `--listen 0.0.0.0` |
| Models not showing in dropdown | Restart ComfyUI after adding new models |
| Can't write to SMB share | Check share permissions (need Read/Write) |
