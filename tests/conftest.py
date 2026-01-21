import sys
from pathlib import Path
from unittest.mock import MagicMock

# ---- Fix import paths ----
ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.append(str(ROOT_DIR / "producer-service" / "src"))
sys.path.append(str(ROOT_DIR / "consumer-service" / "src"))
sys.path.append(str(ROOT_DIR / "producer-service"))
sys.path.append(str(ROOT_DIR / "consumer-service"))

# ---- Mock infrastructure / external libraries ----
sys.modules["redis"] = MagicMock()
sys.modules["psycopg2"] = MagicMock()
sys.modules["pika"] = MagicMock()
sys.modules["loguru"] = MagicMock()   # ✅ ADD THIS LINE
