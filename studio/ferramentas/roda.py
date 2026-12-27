"""Executor da fila do Studio: roda qualquer ferramenta, grava o registro e obedece a pausa.
roda.py registro.log programa argumentos...     pausa: criar registro.log.pausa. Cancelar: encerrar a árvore deste processo."""
import json, os, subprocess, sys, threading, time
import psutil
log, cmd = sys.argv[1], sys.argv[2:]; t0 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(log)), exist_ok=True)
arq = open(log, "w", encoding="utf8", buffering=1); trava = threading.Lock()
def ln(s):
    with trava: arq.write(s.rstrip("\r\n") + "\n")
env = dict(os.environ, PYTHONUTF8="1", PYTHONUNBUFFERED="1")
try: p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
except OSError as e: ln(json.dumps(dict(etapa="erro", pct=1, erro=f"Não consegui abrir o programa: {e}"), ensure_ascii=False)); ln(json.dumps(dict(fim=1, codigo=127))); sys.exit(127)
def vigia():
    parado = False
    while p.poll() is None:
        quer = os.path.exists(log + ".pausa")
        if quer != parado:
            try:
                raiz = psutil.Process(p.pid)
                for q in raiz.children(recursive=True) + [raiz]: q.suspend() if quer else q.resume()
                parado = quer
            except psutil.Error: pass
        time.sleep(.25)
threading.Thread(target=vigia, daemon=True).start()
for b in p.stdout: ln(b.decode("utf8", "replace"))
c = p.wait(); ln(json.dumps(dict(fim=1, codigo=c, segundos=round(time.time() - t0, 1)))); sys.exit(c)
