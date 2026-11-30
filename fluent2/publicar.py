#!/usr/bin/env python3
"""Gera, verifica e prepara somente os arquivos de tema para publicação."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from aplicar import ASSETS, FILES, apply

ROOT = Path(__file__).resolve().parent.parent
GENERATED = {f"{ASSETS}/{name}" for name in (*FILES, "rotas.js")}


def git(*args):
    return subprocess.check_output(
        ["git", "-C", str(ROOT), *args], stderr=subprocess.DEVNULL
    )


def inventory(root):
    result = {}
    for directory, dirs, files in os.walk(root):
        base = Path(directory)
        if base == root:
            dirs[:] = [name for name in dirs if name not in (".git", "fluent2")]
        for name in dirs + files:
            if (base / name).is_symlink():
                raise ValueError("Link simbólico não permitido na exportação")
        for name in files:
            path = base / name
            if base == root and name == ".git":
                continue
            if not path.is_file():
                raise ValueError("Arquivo não regular na exportação")
            result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def routes_from(output):
    text = (output / ASSETS / "rotas.js").read_text(encoding="utf-8")
    match = re.fullmatch(r"window\.__avaRotas\s*=\s*(\[.*\]);\s*", text, re.S)
    if not match:
        raise ValueError("Inventário de rotas inválido")
    routes = json.loads(match.group(1))
    if not isinstance(routes, list) or not routes:
        raise ValueError("Nenhuma rota para publicação")
    for route in routes:
        if not isinstance(route, str) or "\\" in route:
            raise ValueError("Rota inválida")
        path = PurePosixPath(route)
        if (path.is_absolute() or path.as_posix() != route or ".." in path.parts
                or len(path.parts) < 2 or not path.parts[0].endswith("_offline")
                or path.suffix != ".html" or "arquivos" in path.parts
                or (len(path.parts) > 2 and path.parts[1] != "paginas")):
            raise ValueError("Rota fora do escopo de publicação")
        page = (output / route).read_text(encoding="utf-8")
        if page.count("<!-- fluent2:inicio -->") != 1 or page.count("<!-- fluent2:fim -->") != 1:
            raise ValueError("Página sem camada única")
    if len(routes) != len(set(routes)):
        raise ValueError("Rotas duplicadas")
    return set(routes)


def main():
    if Path(os.fsdecode(git("rev-parse", "--show-toplevel").strip())).resolve() != ROOT:
        raise ValueError("Execute a partir do checkout de publicação")
    if git("status", "--porcelain", "--untracked-files=all").strip():
        raise ValueError("Checkout deve estar limpo antes da transformação")

    original = inventory(ROOT)
    with tempfile.TemporaryDirectory(prefix="ava-fluent2-") as tmp:
        first, second = Path(tmp) / "primeira", Path(tmp) / "segunda"
        count = apply(ROOT, first)
        routes = routes_from(first)
        if count != len(routes):
            raise ValueError("Contagem de rotas inconsistente")
        apply(first, second)
        candidate = inventory(first)
        if candidate != inventory(second):
            raise ValueError("Transformação não idempotente")
        if set(original) - set(candidate):
            raise ValueError("A transformação removeu arquivos da exportação")
        if not routes.issubset(original) or not GENERATED.issubset(candidate):
            raise ValueError("Rotas ou recursos esperados ausentes")
        changes = {name for name, digest in candidate.items() if original.get(name) != digest}
        if not changes.issubset(routes | GENERATED):
            raise ValueError("Alteração fora do escopo permitido")
        for name in sorted(changes):
            target = ROOT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(first / name, target)
        if changes:
            git("--literal-pathspecs", "add", "--", *sorted(changes))
            staged = {os.fsdecode(p) for p in git("diff", "--cached", "--name-only", "-z").split(b"\0") if p}
            if staged != changes:
                raise ValueError("Arquivos preparados para commit não correspondem à validação")
            for name in staged:
                if hashlib.sha256(git("show", ":" + name)).hexdigest() != candidate[name]:
                    raise ValueError("Conteúdo preparado para commit difere da versão validada")
        print(f"{count} páginas verificadas; {len(changes)} arquivos preparados para publicação.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError):
        sys.exit("Publicação interrompida. Verifique a exportação e a validação em um checkout local.")
