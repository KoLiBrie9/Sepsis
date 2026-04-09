import subprocess
import sys
import signal

# Fichiers à lancer (doivent déjà exister)
STREAM_SCRIPT = "write_stream.py"
RISK_SCRIPT = "compute_risk.py"

processes = []

def start_process(script_name: str):
    # On lance "python script.py" avec le même interpréteur que ton venv
    p = subprocess.Popen([sys.executable, script_name])
    processes.append(p)
    return p

def stop_all():
    print("\n Arrêt des scripts...")
    for p in processes:
        if p.poll() is None:  # encore en cours
            p.terminate()
    # petite "seconde chance"
    for p in processes:
        try:
            p.wait(timeout=3)
        except subprocess.TimeoutExpired:
            p.kill()

def handle_signal(sig, frame):
    stop_all()
    sys.exit(0)

if __name__ == "__main__":
    # CTRL+C -> stop propre
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    print(" Lancement du stream + risk en parallèle")
    print(f" - {STREAM_SCRIPT}")
    print(f" - {RISK_SCRIPT}")

    start_process(STREAM_SCRIPT)
    start_process(RISK_SCRIPT)

    # On garde le script vivant tant qu'il y a des subprocess
    for p in processes:
        p.wait()