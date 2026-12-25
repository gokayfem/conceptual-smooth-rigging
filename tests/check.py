"""Run from any directory with Python 3.12, NumPy and SciPy. No Blender or downloads."""

import ast
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "conceptual-smooth-rigging"
ORC = ROOT / "examples" / "orc"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sources():
    yield from ROOT.glob("*.md")
    for name in (
        "adapters",
        "prompts",
        "skills",
        "examples",
        "tests",
        "docs",
        "gallery",
    ):
        folder = ROOT / name
        yield from folder.rglob("*.md")
        yield from folder.rglob("*.mdc")
        yield from folder.rglob("*.py")
        yield from folder.rglob("*.html")


def check_sources():
    # Check the inline Markdown file links and images used here, including
    # linked thumbnails. Skip fenced commands, anchors and external URLs.
    for path in sources():
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".py":
            ast.parse(text, filename=str(path))
            continue
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        targets = re.findall(r"\]\(\s*(<[^>]+>|[^\s)]+)", text)
        targets += re.findall(
            r"""<(?:img|a)\s+[^>]*?\b(?:src|href)=["']([^"']+)["']""", text
        )
        for raw in targets:
            url = urlsplit(raw.strip("<>"))
            if url.scheme or url.netloc or not url.path:
                continue
            target = (path.parent / unquote(url.path)).resolve()
            require(
                target.is_relative_to(ROOT) and target.exists(),
                f"{path.relative_to(ROOT)} links to missing or outside path {raw}",
            )


def check_skill():
    for name in ("README.md", "AGENTS.md", "prompt.md"):
        require((ROOT / name).is_file(), f"Missing {name}")
    for name in ("adapters", "prompts"):
        require(any((ROOT / name).iterdir()), f"Empty {name}")
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    require(front, "Missing skill front matter")
    require(f"name: {SKILL.name}" in front[1].splitlines(), "Skill name mismatch")
    require(re.search(r"^description: .+", front[1], re.M), "Missing skill description")
    require((SKILL / "agents/openai.yaml").is_file(), "Missing agent metadata")
    for name in ("references", "scripts", "assets"):
        require(any((SKILL / name).iterdir()), f"Empty {name}")
    for path in (SKILL / "assets").iterdir():
        require(path.is_file() and path.stat().st_size > 0, f"Empty asset {path}")
        if path.suffix == ".zip":
            with ZipFile(path) as z:
                require(z.namelist() and z.testzip() is None, f"Invalid archive {path}")
                for name in z.namelist():
                    p = PurePosixPath(name)
                    require(
                        not p.is_absolute() and ".." not in p.parts,
                        f"Invalid archive member {path.name}/{name}",
                    )


def check_fit():
    data = np.load(ORC / "aniso.npy", allow_pickle=False)
    require(data.shape == (2400, 2, 2) and np.isfinite(data).all(), "Invalid thigh fit")
    with np.load(ORC / "bind.npz", allow_pickle=False) as bind:
        require(bind["keys"].shape == (28,), "Invalid bone names")
        shapes = {
            "parents": (28,),
            "K": (28, 3),
            "D": (28, 3),
            "right": (187399, 4),
            "left": (187399, 4),
        }
        for key, shape in shapes.items():
            data = bind[key]
            require(
                data.shape == shape and np.isfinite(data).all(),
                f"Invalid bind data {key}",
            )


def main():
    check_sources()
    check_skill()
    check_fit()
    for name in ("compare_views", "dynamics", "measure_motion", "gliding", "hip_fit"):
        flags = [] if name == "hip_fit" else ["--self-test"]
        subprocess.run(
            [sys.executable, "-B", name + ".py", *flags],
            check=True,
            cwd=SKILL / "scripts",
        )
    print("Repository and synthetic checks passed.")


if __name__ == "__main__":
    main()
