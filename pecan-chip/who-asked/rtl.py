"""Digital fixture. Run python3 -B rtl.py with Icarus and vvp on PATH."""
import subprocess
import tempfile
from pathlib import Path

src=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="who-asked-") as temp:
    subprocess.run(["iverilog","-g2012","-Wall","-s","tests","-o","bench",
                    src.parent/"the-witness"/"witness.sv",src/"ticket_bridge.sv",
                    src/"bridge_tb.sv"],cwd=temp,check=True,timeout=30)
    subprocess.run(["vvp","bench"],cwd=temp,check=True,timeout=30)
