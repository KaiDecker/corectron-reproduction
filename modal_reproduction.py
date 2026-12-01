"""On-demand Modal CPU entry point for the complete reproduction."""

import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

import modal

ROOT = Path(__file__).resolve().parent
image = (modal.Image.debian_slim(python_version="3.11.6")
         .pip_install_from_requirements(str(ROOT / "requirements.txt"))
         .add_local_dir(str(ROOT / "src"), remote_path="/reproduction/src", ignore=["**/__pycache__/**"])
         .add_local_file(str(ROOT / "reproduce.py"), remote_path="/reproduction/reproduce.py"))
app = modal.App("corectron-reproduction")


@app.function(image=image, cpu=4.0, memory=2048, timeout=600, max_containers=1, retries=0)
def run_cpu_sweep():
    with TemporaryDirectory() as temp:
        output = Path(temp) / "run"
        completed = subprocess.run([sys.executable, "reproduce.py", "--output", str(output), "--workers", "4"],
                                   cwd="/reproduction", check=False)
        (output / "execution_origin.json").write_text(json.dumps({
            "execution_origin": "Modal CPU", "cpu_request": 4.0, "memory_mib": 2048,
            "timeout_seconds": 600, "exit_code": completed.returncode,
        }, indent=2) + "\n", encoding="utf-8")
        bundle = io.BytesIO()
        with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(output.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(output))
        return completed.returncode, bundle.getvalue()


@app.local_entrypoint()
def main(output: str = "corectron-modal-results.zip"):
    path = Path(output)
    if path.exists():
        raise FileExistsError(path)
    status, bundle = run_cpu_sweep.remote()
    with path.open("xb") as handle:
        handle.write(bundle)
    print(f"Modal CPU evidence downloaded to {path.name}")
    if status:
        raise SystemExit(status)
