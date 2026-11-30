#!/usr/bin/env python3
"""Aplica a camada Fluent 2 a uma exportação estática do AVA."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

from atividades import adequar

ASSETS = "_recursos_AVA/fluent2"
FILES = ("tokens.css", "moodle.css", "theme.js", "dark_theme_24_regular.svg",
         "FLUENT_ICONS_LICENSE.txt")
BLOCK = re.compile(r"<!-- fluent2:inicio -->.*?<!-- fluent2:fim -->", re.S)
BODY = re.compile(r"<body\b[^>]*>", re.I)
CLASS = re.compile(r"""\sclass\s*=\s*(["'])(.*?)\1""", re.I | re.S)
LEGACY = re.compile(r"""<link\b[^>]*\bhref\s*=\s*["'](?:[^"']*/)?tema_pirata\.css["'][^>]*>""", re.I)
FORUM_TABLE = re.compile(r"""<table\b(?=[^>]*\bclass=["'][^"']*\bdiscussion-list\b)[^>]*>.*?</table\s*>""", re.I | re.S)
ROOT_PAGES = {
    "PaginaInicial_offline/index.html": "inicio",
    "Painel_offline/index.html": "painel",
    "MeusCursos_offline/index.html": "meuscursos",
}


def transform(source, route, assets):
    body = BODY.search(source)
    if body is None:
        raise ValueError("Elemento body ausente")
    classes = CLASS.search(body[0])
    names = classes[2].split() if classes else []
    names = [name for name in names if name != "ava-offline" and not name.startswith("ava-familia-")]
    course_index = len(Path(route).parts) == 2 and "pagelayout-course" in names
    family = ROOT_PAGES.get(route, "curso" if course_index else "pagina")
    families = [family]
    if "page-mod-page-view" in body[0]:
        families.append("conteudo")
    if "assets/offline.js" in source or route.startswith("BancoDeDadosII_offline/"):
        families.append("banco")
    if ("page-mod-assign-" in body[0] or "path-mod-assign" in names
            or Path(route).name.startswith("assign_")):
        source, _ = adequar(source)
        families = ["curso", "atividade", *[name for name in families if name == "banco"]]
    if family == "pagina" and "page-mod-forum-view" in body[0] and "ava-table-scroll" not in source:
        source = FORUM_TABLE.sub(
            lambda match: '<div class="ava-table-scroll">' + match[0] + "</div>", source
        )

    names = list(dict.fromkeys(names + ["ava-offline"] + [
        "ava-familia-" + name for name in families
    ]))
    attribute = ' class="' + " ".join(names) + '"'
    new_body = CLASS.sub(lambda _: attribute, body[0], count=1) if classes else body[0][:-1] + attribute + ">"
    source = BODY.sub(lambda _: new_body, source, count=1)
    head_end = re.search(r"</head\s*>", source, re.I)
    if not head_end:
        raise ValueError("Elemento head ausente")
    head = LEGACY.sub("", BLOCK.sub("", source[:head_end.start()]))
    if "<!-- fluent2:inicio -->" in head or "<!-- fluent2:fim -->" in head:
        raise ValueError("Bloco Fluent incompleto")
    viewport = ""
    # O REA também exporta a meta viewport fora do head.
    if not re.search(r"""<meta\b[^>]*\bname\s*=\s*["']viewport["']""", head + source[head_end.start():], re.I):
        viewport = '<meta name="viewport" content="width=device-width, initial-scale=1">'
    block = (
        "<!-- fluent2:inicio -->" + viewport
        + f'<link rel="stylesheet" href="{assets}/tokens.css">'
        + f'<link rel="stylesheet" href="{assets}/moodle.css">'
        + f'<script src="{assets}/rotas.js"></script>'
        + f'<script src="{assets}/theme.js"></script>'
        + "<!-- fluent2:fim -->"
    )
    return head + block + source[head_end.start():]


def apply(origin, destination):
    origin, destination = origin.resolve(strict=True), destination.resolve()
    if destination.exists() or origin in destination.parents:
        raise ValueError("Escolha um destino novo, fora da origem")
    required = ("Abrir AVA.html", *ROOT_PAGES)
    if any(not (origin / name).is_file() or not (origin / name).stat().st_size for name in required):
        raise ValueError("Porta de entrada ou página principal ausente ou vazia")
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        stage = Path(temporary) / "site"
        shutil.copytree(origin, stage, ignore=lambda directory, names: (
            {".git", "fluent2"}.intersection(names) if Path(directory) == origin else ()
        ))
        assets = stage / ASSETS
        assets.mkdir(parents=True, exist_ok=True)
        for name in FILES:
            shutil.copyfile(Path(__file__).with_name(name), assets / name)
        routes = []
        for page in sorted(stage.glob("*_offline/**/*.html")):
            relative = page.relative_to(stage)
            if (len(relative.parts) > 2 and relative.parts[1] != "paginas") or "arquivos" in relative.parts:
                continue
            route = relative.as_posix()
            try:
                source = page.read_bytes().decode("utf-8")
                if len(relative.parts) == 2 and page.name != "index.html":
                    body = BODY.search(source)
                    if body and not re.search(r"""\bid\s*=\s*["']page-""", body[0], re.I):
                        continue
                prefix = Path(os.path.relpath(assets, page.parent)).as_posix()
                page.write_bytes(transform(source, route, prefix).encode("utf-8"))
            except ValueError as error:
                raise ValueError(f"{route}: {error}") from error
            routes.append(route)
        if not routes:
            raise ValueError("Nenhuma página offline encontrada")
        (assets / "rotas.js").write_text(
            "window.__avaRotas = " + json.dumps(routes, ensure_ascii=True) + ";\n",
            encoding="utf-8",
        )
        stage.rename(destination)
    return len(routes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    try:
        print(f"{apply(args.origem, args.destino)} páginas atualizadas.")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
