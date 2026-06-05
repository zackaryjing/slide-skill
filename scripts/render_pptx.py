#!/usr/bin/env python3
"""Render a PPTX into versioned PNG artifacts for visual review.

Each run gets its own directory:

  <out-root>/<deck-stem>/<timestamp>-<label>/
    source.pptx
    deck.pdf
    slides/slide-001.png
    manifest.json

The script uses LibreOffice for PPTX -> PDF and pdftoppm for PDF -> PNG.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"required tool not found on PATH: {name}")
    return path


def safe_label(raw: str | None) -> str:
    if not raw:
        return "render"
    out = []
    for ch in raw.strip().lower():
        if ch.isalnum() or ch in ("-", "_"):
            out.append(ch)
        elif ch.isspace():
            out.append("-")
    return "".join(out).strip("-_") or "render"


def unique_run_dir(root: Path, deck_stem: str, label: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = root / deck_stem / f"{stamp}-{label}"
    if not base.exists():
        return base
    for i in range(2, 100):
        candidate = root / deck_stem / f"{stamp}-{label}-{i:02d}"
        if not candidate.exists():
            return candidate
    raise RuntimeError("could not allocate a unique render directory")


def run_checked(
    cmd: list[str],
    cwd: Path | None = None,
    timeout: int = 120,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            cmd,
            cwd=cwd,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            env=env,
        )
    except subprocess.CalledProcessError as exc:
        msg = [
            f"command failed with exit code {exc.returncode}",
            "cmd: " + " ".join(cmd),
        ]
        if exc.stdout:
            msg.append("stdout:\n" + exc.stdout)
        if exc.stderr:
            msg.append("stderr:\n" + exc.stderr)
        raise RuntimeError("\n".join(msg)) from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"command timed out after {timeout}s: {' '.join(cmd)}"
        ) from exc


def render_pptx(
    pptx: Path,
    out_root: Path,
    label: str,
    dpi: int,
    soffice_timeout: int,
    pdftoppm_timeout: int,
) -> Path:
    pptx = pptx.resolve()
    if not pptx.exists():
        raise FileNotFoundError(pptx)
    if pptx.suffix.lower() != ".pptx":
        raise ValueError(f"expected a .pptx file, got: {pptx}")

    soffice = require_tool("soffice")
    pdftoppm = require_tool("pdftoppm")

    run_dir = unique_run_dir(out_root.resolve(), pptx.stem, safe_label(label))
    slides_dir = run_dir / "slides"
    slides_dir.mkdir(parents=True)

    source_copy = run_dir / "source.pptx"
    pdf_out = run_dir / "deck.pdf"
    shutil.copy2(pptx, source_copy)

    convert_dir = run_dir / "_lo"
    lo_profile = run_dir / "_lo-profile"
    xdg_config = run_dir / "_xdg-config"
    xdg_cache = run_dir / "_xdg-cache"
    xdg_runtime = run_dir / "_xdg-runtime"
    convert_dir.mkdir()
    lo_profile.mkdir()
    xdg_config.mkdir()
    xdg_cache.mkdir()
    xdg_runtime.mkdir()
    xdg_runtime.chmod(0o700)
    env = os.environ.copy()
    env["HOME"] = str(lo_profile)
    env["XDG_CONFIG_HOME"] = str(xdg_config)
    env["XDG_CACHE_HOME"] = str(xdg_cache)
    env["XDG_RUNTIME_DIR"] = str(xdg_runtime)
    lo = run_checked(
        [
            soffice,
            "--headless",
            "--norestore",
            "--nologo",
            "--nofirststartwizard",
            f"-env:UserInstallation=file://{lo_profile}",
            "--convert-to",
            "pdf",
            "--outdir",
            str(convert_dir),
            str(source_copy),
        ],
        timeout=soffice_timeout,
        env=env,
    )
    pdfs = sorted(convert_dir.glob("*.pdf"))
    if not pdfs:
        raise RuntimeError("LibreOffice did not produce a PDF")
    shutil.move(str(pdfs[0]), pdf_out)
    shutil.rmtree(convert_dir)

    ppm = run_checked(
        [
            pdftoppm,
            "-png",
            "-r",
            str(dpi),
            str(pdf_out),
            str(slides_dir / "slide"),
        ],
        timeout=pdftoppm_timeout,
    )
    raw_pngs = sorted(slides_dir.glob("slide-*.png"))
    if not raw_pngs:
        raise RuntimeError("pdftoppm did not produce any PNG slides")
    pngs: list[Path] = []
    for idx, src in enumerate(raw_pngs, 1):
        dst = slides_dir / f"slide-{idx:03d}.png"
        if src != dst:
            src.rename(dst)
        pngs.append(dst)

    manifest = {
        "source_pptx": str(pptx),
        "run_dir": str(run_dir),
        "source_copy": str(source_copy),
        "pdf": str(pdf_out),
        "dpi": dpi,
        "slide_count": len(pngs),
        "slides": [str(p) for p in pngs],
        "tools": {
            "soffice": soffice,
            "pdftoppm": pdftoppm,
        },
        "timeouts": {
            "soffice_seconds": soffice_timeout,
            "pdftoppm_seconds": pdftoppm_timeout,
        },
        "commands": {
            "soffice_stdout": lo.stdout,
            "soffice_stderr": lo.stderr,
            "pdftoppm_stdout": ppm.stdout,
            "pdftoppm_stderr": ppm.stderr,
        },
    }
    (run_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return run_dir


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx", type=Path, help="PPTX file to render")
    parser.add_argument(
        "--out-root",
        type=Path,
        default=Path("_renders"),
        help="root directory for render artifacts",
    )
    parser.add_argument("--label", default="render", help="short version label")
    parser.add_argument("--dpi", type=int, default=144)
    parser.add_argument("--soffice-timeout", type=int, default=180)
    parser.add_argument("--pdftoppm-timeout", type=int, default=120)
    args = parser.parse_args()

    try:
        run_dir = render_pptx(
            args.pptx,
            args.out_root,
            args.label,
            args.dpi,
            args.soffice_timeout,
            args.pdftoppm_timeout,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    print(f"Rendered {manifest['slide_count']} slide(s)")
    print(f"Run dir: {run_dir}")
    print(f"Manifest: {run_dir / 'manifest.json'}")
    for slide in manifest["slides"]:
        print(slide)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
