"""From this folder on Linux with a C11 compiler. No disk vectors or device access."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="ticks-") as d:
    binary = Path(d)/"decoder"
    subprocess.run(["cc","-std=c11","-Wall","-Wextra","-Werror","-O1",
                    str(root/"test_split.c"),"-lm","-o",str(binary)],check=True,timeout=25)
    subprocess.run([str(binary)],check=True,timeout=10)
