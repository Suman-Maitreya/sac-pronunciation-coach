# SAC project setup (Windows, RTX 5060)

1. Install Python 3.11 (python.org). Tick "Add python.exe to PATH".
2. Open a terminal in D:\Suman\COLLEGE\SEM-6\SP\SAC and create an environment:
       python -m venv .venv
       .venv\Scripts\activate
3. Install PyTorch built for CUDA 12.8 (needed for the RTX 50-series, sm_120):
       pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
4. Install the rest:
       pip install -r requirements.txt
5. Check everything:
       python scripts\setup_check.py
   You want: "sm_120" in the arch list, your GPU name, and "SPARC OK".
   If a package pulled in an older torch, repeat step 3.
6. Open the first notebook:
       jupyter notebook notebooks\01_hello_sparc.ipynb
