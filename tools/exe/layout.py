"""Locations shared by installed tools and a proposal checkout."""
from pathlib import Path
import os, sys
PACKAGE = Path(__file__).resolve().parent
R = next(p for p in PACKAGE.parents if (p/"tools/link/game.lnk").is_file() and (p/"config/units.json").is_file())
W = Path(os.environ.get("LAMEDUKE_EXE_WORK", R/"build/exe")).resolve()
ASSETS = R/"assets"
sys.path.insert(0, str(R/"tools"))
from common import sha256_file as sha, dump_json, TOOLS_DIR
OBSERVER = TOOLS_DIR/"dosbox-x-2026.08.31-simant-acceptance/dosbox-x-v3.exe"
OBSERVER_HASH = "e5b9a81acb208bab48cb01a7dac9691cd06674fac877abce54e4693ece6dbff9"
