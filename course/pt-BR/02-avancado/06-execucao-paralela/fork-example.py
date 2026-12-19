import os
import sys

if hasattr(os, "fork"):
    pid = os.fork()
    if pid == 0:
        print("Filho:", os.getpid(), flush=True)
        os.execl(sys.executable, sys.executable, "son.py", "exemplo")
    os.waitpid(pid, 0)
    print("Pai aguardou o filho:", pid)
else:
    print("Este exemplo de os.fork() requer um sistema Unix, como o Linux do Colab.")
