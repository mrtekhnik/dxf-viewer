import subprocess
o=subprocess.run(['node','/tmp/claude-0/t/g/t93.js'],capture_output=True,text=True,timeout=110);print(o.stdout[-1500:]);print(o.stderr[-800:])
