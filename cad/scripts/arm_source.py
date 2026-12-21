"""Resolve the arm checkout without fetching files or changing Git state."""
import os
from pathlib import Path


def arm_source():
    repo = Path(__file__).resolve().parents[2]
    override = os.environ.get("QDD_ARM_DIR")
    candidates = [Path(override)] if override else [repo / "qdd-arm-cad", repo.parent / "qdd-arm-cad"]
    for folder in candidates:
        if (folder / "build_arm_cad.py").is_file():
            return str(folder.resolve())
    raise FileNotFoundError(
        "Missing arm CAD. Run git submodule update --init --recursive "
        "with repository access, or set QDD_ARM_DIR to an arm checkout."
    )
