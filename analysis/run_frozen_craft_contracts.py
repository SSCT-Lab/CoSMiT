"""Apply the existing CoSMiT registered behavior experiment to the sealed inputs."""
import argparse
from pathlib import Path
import runpy
import sys
import tempfile
import zipfile

from freeze_craft_and_replay import ROOT, DATA, PACKAGE, OUT, digest, encode, read


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT / "cosmit-registered-behavior")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    output = args.output.resolve()
    runner = DATA / "run_cosmit_behavior_checks.py"
    with tempfile.TemporaryDirectory(prefix="craft-contracts-") as work:
        base = Path(work)
        with zipfile.ZipFile(PACKAGE) as archive:
            archive.extractall(base)
        for name, expected in read(base / "SHA256.json").items():
            if digest((base / name).read_bytes()) != expected:
                raise ValueError(name)
        sys.path[:0] = [str(base),str(DATA),str(ROOT / "src")]
        sys.argv = [str(runner), "--output", str(output), "--workers", str(args.workers)]
        runpy.run_path(str(runner), run_name="__main__")
        path = output / "summary.json"
        report = read(path)
        report["package_sha256"] = digest(PACKAGE.read_bytes())
        report["runner_sha256"] = digest(runner.read_bytes())
        path.write_bytes(encode(report))
