from pathlib import Path
import shutil

def emit() -> Path:
    out = Path("/output")
    out.mkdir(parents=True, exist_ok=True)
    target = out / "PREDICTED.json"
    shutil.copyfile("PREDICTED.json", target)
    return target


if __name__ == "__main__":
    print(f"predicted agent manifest copied to {emit()}")
