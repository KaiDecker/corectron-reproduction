"""On-demand Modal CPU entry point for the complete reproduction."""

import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import zipfile

import modal

ROOT = Path(__file__).resolve().parent
image = (modal.Image.from_registry("python:3.11.6-slim-bookworm")
         .pip_install_from_requirements(str(ROOT / "requirements.txt"))
         .add_local_dir(str(ROOT / "src"), remote_path="/reproduction/src", ignore=["**/__pycache__/**"])
         .add_local_file(str(ROOT / "reproduce.py"), remote_path="/reproduction/reproduce.py"))
app = modal.App("corectron-reproduction")


@app.function(image=image, cpu=4.0, memory=2048, timeout=600, max_containers=1, retries=0)
def run_cpu_sweep():
    with TemporaryDirectory() as temp:
        output = Path(temp) / "run"
        started = perf_counter()
        cpuinfo = Path("/proc/cpuinfo").read_text(encoding="utf-8")
        cpu_model = next((line.partition(":")[2].strip() for line in cpuinfo.splitlines()
                          if line.startswith("model name")), "unavailable")
        completed = subprocess.run([sys.executable, "reproduce.py", "--output", str(output), "--workers", "4"],
                                   cwd="/reproduction", check=False)
        origin = {
            "execution_origin": "Modal CPU", "cpu_request": 4.0, "memory_mib": 2048,
            "timeout_seconds": 600, "exit_code": completed.returncode,
            "max_containers": 1, "automatic_retries": 0,
            "cpu_model": cpu_model, "architecture": platform.machine(),
            "affinity_logical_cpus": len(os.sched_getaffinity(0)),
            "function_call_id": modal.current_function_call_id(),
            "reproduction_elapsed_seconds": perf_counter() - started,
        }
        for name in ("cpu.max", "memory.max", "memory.peak"):
            path = Path("/sys/fs/cgroup") / name
            if path.is_file():
                origin[name] = path.read_text(encoding="utf-8").strip()
        (output / "execution_origin.json").write_text(json.dumps(origin, indent=2) + "\n", encoding="utf-8")
        print(f"Modal CPU sweep exit={completed.returncode} elapsed_s={origin['reproduction_elapsed_seconds']:.3f}",
              flush=True)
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
