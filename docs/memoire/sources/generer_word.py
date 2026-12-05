"""Assemble les fichiers 01 à 07 du dossier du mémoire en un seul document Word, diagrammes compris.

Rejouable : `python docs/memoire/sources/generer_word.py` (Windows, Microsoft Word installé).
Le Markdown est converti en HTML (convertisseur minimal, sans dépendance), puis Word ouvre le HTML,
intègre les images dans le document et l'enregistre en .docx.
"""
from __future__ import annotations

import html
import re
import struct
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
MEMOIRE = ICI.parent
FICHIERS = [
    "01-cahier-des-charges-allege.md",
    "02-diagrammes-cas-d-utilisation.md",
    "03-diagrammes-de-classes.md",
    "04-MCD-modele-conceptuel.md",
    "05-MLD-modele-logique.md",
    "06-MPD-modele-physique.md",
    "07-MOT-modele-organisationnel.md",
]
SORTIE = MEMOIRE / "DALIL-conception-UML-Merise.docx"
LARGEUR_MAX = 640  # pixels, environ 17 cm


def taille_png(p: Path) -> tuple[int, int]:
    with p.open("rb") as f:
        tete = f.read(24)
    return struct.unpack(">II", tete[16:24])


def en_ligne(t: str) -> str:
    t = html.escape(t, quote=False).replace("&lt;ins&gt;", "<u>").replace("&lt;/ins&gt;", "</u>")
    t = re.sub(r"`([^`]+)`", r'<span style="font-family:Consolas">\1</span>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<i>\1</i>", t)
    return t


def convertir(md: str) -> str:
    out, lignes, i = [], md.splitlines(), 0
    while i < len(lignes):
        l = lignes[i]
        if not l.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4}) (.*)", l)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{en_ligne(m.group(2))}</h{n}>")
            i += 1
            continue
        m = re.match(r"^!\[(.*?)\]\((.*?)\)", l)
        if m:
            chemin = MEMOIRE / m.group(2)
            w, h = taille_png(chemin)
            larg = min(LARGEUR_MAX, w // 2)
            haut = round(h * larg / w)
            out.append(f'<p align="center"><img src="{chemin.as_uri()}" width="{larg}" height="{haut}"></p>'
                       f'<p align="center"><i>{en_ligne(m.group(1))}</i></p>')
            i += 1
            continue
        if l.startswith("|"):
            rangs = []
            while i < len(lignes) and lignes[i].startswith("|"):
                cellules = [c.strip() for c in lignes[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cellules):
                    rangs.append(cellules)
                i += 1
            t = ['<table border="1" cellspacing="0" cellpadding="4" style="border-collapse:collapse;font-size:9pt">']
            for k, r in enumerate(rangs):
                balise = "th" if k == 0 else "td"
                fond = ' style="background:#dfe9f7"' if k == 0 else ""
                t.append("<tr>" + "".join(f"<{balise}{fond}>{en_ligne(c)}</{balise}>" for c in r) + "</tr>")
            t.append("</table>")
            out.append("".join(t))
            continue
        if re.match(r"^\s*(-|\d+\.) ", l):
            ordonnee = bool(re.match(r"^\s*\d+\.", l))
            items = []
            while i < len(lignes) and re.match(r"^\s*(-|\d+\.) ", lignes[i]):
                items.append(re.sub(r"^\s*(-|\d+\.) ", "", lignes[i]))
                i += 1
                while i < len(lignes) and lignes[i].startswith("  ") and lignes[i].strip():
                    items[-1] += " " + lignes[i].strip()
                    i += 1
            b = "ol" if ordonnee else "ul"
            out.append(f"<{b}>" + "".join(f"<li>{en_ligne(x)}</li>" for x in items) + f"</{b}>")
            continue
        para = [l]
        i += 1
        while i < len(lignes) and lignes[i].strip() and not re.match(r"^(#|!\[|\||\s*(-|\d+\.) )", lignes[i]):
            para.append(lignes[i])
            i += 1
        out.append(f"<p>{en_ligne(' '.join(para))}</p>")
    return "\n".join(out)


def main() -> None:
    corps = []
    for k, nom in enumerate(FICHIERS):
        if k:
            corps.append('<br clear="all" style="page-break-before:always">')
        corps.append(convertir((MEMOIRE / nom).read_text(encoding="utf-8")))
    page = ("<!doctype html><html><head><meta charset='utf-8'><style>"
            "body{font-family:Calibri;font-size:11pt} h1{font-size:18pt;color:#1f3a63} h2{font-size:14pt;color:#1f3a63}"
            "h3{font-size:12pt} td,th{vertical-align:top}</style></head><body>" + "\n".join(corps) + "</body></html>")
    tmp = ICI / "_assemblage.html"
    tmp.write_text(page, encoding="utf-8")
    ps = f"""
$w = New-Object -ComObject Word.Application
$w.Visible = $false
try {{
  $d = $w.Documents.Open('{tmp}')
  foreach ($s in @($d.InlineShapes)) {{ if ($s.LinkFormat) {{ $s.LinkFormat.SavePictureWithDocument = $true; $s.LinkFormat.BreakLink() }} }}
  $d.PageSetup.LeftMargin = 56.7; $d.PageSetup.RightMargin = 56.7
  $d.SaveAs2('{SORTIE}', 16)
  $d.Close()
}} finally {{ $w.Quit() }}
"""
    try:
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"Écrit : {SORTIE}")


if __name__ == "__main__":
    sys.exit(main())
