import subprocess
def execute(cmd,d,log,timeout=155):
    p=subprocess.run(cmd,cwd=d,capture_output=True,text=True,timeout=timeout)
    if p.returncode:raise RuntimeError((log,p.stdout[-200:],p.stderr[-400:]))
    return p.stdout
