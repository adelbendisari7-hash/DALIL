"""Hébergement d'essai : crée les tables dans la base Supabase et y recopie la base de connaissances du portable.

    backend\\.venv\\Scripts\\python deploy\\essai\\copier_connaissances.py

Les vecteurs de la recherche hybride sont rangés par NUMÉRO de passage (ml/artifacts/vectors/chunk_ids.json) : les
passages sont recopiés avec leurs numéros, sinon la recherche serait fausse. Seule la table knowledge_chunks est
recopiée (textes sous licence, data/SOURCES.md) : aucun compte, aucune donnée personnelle du portable ne part.
Le reste (référentiels, démonstration) est créé par le Space à son démarrage. Rejouable (passages mis à jour).
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from preparer_space import read_env  # noqa: E402


def main() -> None:
    url = read_env(HERE / ".env.essai").get("DALIL_DATABASE_URL", "")
    if not url.startswith("postgresql"):
        raise SystemExit("deploy/essai/.env.essai : DALIL_DATABASE_URL (Supabase) manquante")
    env = {**os.environ, "DALIL_DATABASE_URL": url}
    print("migrations sur Supabase...")
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT / "backend", env=env, check=True)

    import sqlite3
    from sqlalchemy import create_engine, text
    from sqlalchemy.dialects.postgresql import insert
    sys.path.insert(0, str(ROOT / "backend"))
    from app.models import KnowledgeChunk

    src = sqlite3.connect(f"file:{ROOT / 'backend' / 'dalil.db'}?mode=ro", uri=True)
    rows = src.execute("select id, source, lang, text, text_original, metadata, license from knowledge_chunks order by id").fetchall()
    import json
    data = [{"id": r[0], "source": r[1], "lang": r[2], "text": r[3], "text_original": r[4],
             "metadata": json.loads(r[5]) if r[5] else None, "license": r[6]} for r in rows]   # colonne « metadata »
    engine = create_engine(url)
    table = KnowledgeChunk.__table__
    with engine.begin() as conn:
        for s in range(0, len(data), 1000):
            stmt = insert(table).values(data[s:s + 1000])
            stmt = stmt.on_conflict_do_update(index_elements=["id"], set_={c: stmt.excluded[c] for c in
                                              ("source", "lang", "text", "text_original", "metadata", "license")})
            conn.execute(stmt)
            print(f"  {min(s + 1000, len(data))} / {len(data)}")
        conn.execute(text("select setval(pg_get_serial_sequence('knowledge_chunks', 'id'), (select max(id) from knowledge_chunks))"))
        n = conn.execute(text("select count(*) from knowledge_chunks")).scalar()
    ids = json.loads((ROOT / "ml" / "artifacts" / "vectors" / "chunk_ids.json").read_text(encoding="utf-8"))
    print(f"{n} passages dans Supabase ; {len(ids)} vecteurs, tous rattachés : {set(ids) <= {d['id'] for d in data}}")


if __name__ == "__main__":
    main()
