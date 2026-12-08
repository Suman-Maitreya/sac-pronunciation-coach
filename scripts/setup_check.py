"""Checks PyTorch sees the RTX 5060 (sm_120) and SPARC runs on one L2-ARCTIC file."""
import os, sys, tempfile
import torch
print("torch", torch.__version__, "| CUDA available:", torch.cuda.is_available())
if not torch.cuda.is_available():
    sys.exit("No CUDA. Reinstall torch from the cu128 index (see SETUP.md step 3).")
print("GPU:", torch.cuda.get_device_name(0))
arch = torch.cuda.get_arch_list(); print("arch list:", arch)
if "sm_120" not in arch:
    sys.exit("This torch build lacks sm_120. Reinstall from the cu128 index.")
print("GPU tensor test:", (torch.randn(2, 2, device="cuda") @ torch.randn(2, 2, device="cuda")).shape)

import librosa, soundfile as sf
from sparc import load_model
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wav = os.path.join(root, "data", "ASI", "wav", "arctic_a0024.wav")
y, _ = librosa.load(wav, sr=16000)
tmp = os.path.join(tempfile.gettempdir(), "sac_check16k.wav"); sf.write(tmp, y, 16000)
coder = load_model("en", device="cuda:0")
code = coder.encode(tmp)
print("ema", code["ema"].shape, "| pitch", code["pitch"].shape, "| spk_emb", code["spk_emb"].shape)
print("SPARC OK")
