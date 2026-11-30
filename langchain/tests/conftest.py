import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))          # perfis_tools, agente, prompt
sys.path.insert(0, str(RAIZ / "tests"))  # fake_model
