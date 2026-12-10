"""Exercice 6 : rapport d'activité des utilisateurs de JSONPlaceholder.

Utilisation :
    python rapport.py                      # rapport complet, CSV + JSON
    python rapport.py --user 3             # un seul utilisateur
    python rapport.py --format csv         # seulement le CSV (ou json)

Requêtes HTTP : 5 au total (une par route : users, posts, comments, todos, albums).
"""
import argparse
import csv
import json
import sys

import api


def compter_par(elements, cle):
    """Compte les éléments par valeur de cle. Ex : {userId: nombre}."""
    comptes = {}
    for e in elements:
        comptes[e[cle]] = comptes.get(e[cle], 0) + 1
    return comptes


def construire_rapport():
    """Interroge l'API (une requête par route) et renvoie une ligne par utilisateur."""
    users = api.appel_api("/users")
    posts = api.appel_api("/posts")
    comments = api.appel_api("/comments")
    todos = api.appel_api("/todos")
    albums = api.appel_api("/albums")

    # --- regroupements (une seule passe sur chaque liste) ---
    articles_par_user = compter_par(posts, "userId")
    albums_par_user = compter_par(albums, "userId")
    taches_par_user = compter_par(todos, "userId")
    terminees_par_user = compter_par([t for t in todos if t["completed"]], "userId")

    comments_par_post = compter_par(comments, "postId")
    comments_recus_par_user = {}
    for p in posts:
        uid = p["userId"]
        comments_recus_par_user[uid] = comments_recus_par_user.get(uid, 0) + comments_par_post.get(p["id"], 0)

    # --- une ligne par utilisateur (ids lus dans l'API, rien en dur) ---
    lignes = []
    for u in users:
        uid = u["id"]
        nb_taches = taches_par_user.get(uid, 0)
        nb_terminees = terminees_par_user.get(uid, 0)
        lignes.append({
            "id": uid,
            "nom": u["name"],
            "ville": u["address"]["city"],
            "articles": articles_par_user.get(uid, 0),
            "commentaires_recus": comments_recus_par_user.get(uid, 0),
            "taches": nb_taches,
            "taux_termine": round(nb_terminees / nb_taches * 100, 1) if nb_taches else 0.0,
            "albums": albums_par_user.get(uid, 0),
        })

    # tri : commentaires reçus décroissant (puis id croissant pour départager)
    lignes.sort(key=lambda l: (-l["commentaires_recus"], l["id"]))
    return lignes


def exporter_csv(lignes, fichier="rapport.csv"):
    with open(fichier, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(lignes[0].keys()))
        writer.writeheader()
        writer.writerows(lignes)
    print(f"→ {fichier} écrit ({len(lignes)} lignes)")


def exporter_json(lignes, fichier="rapport.json"):
    with open(fichier, "w", encoding="utf-8") as f:
        json.dump(lignes, f, indent=2, ensure_ascii=False)
    print(f"→ {fichier} écrit")


def afficher_resume(lignes):
    # « plus actif » = le plus d'articles + commentaires reçus + tâches terminées
    def activite(l):
        return l["articles"] + l["commentaires_recus"] + round(l["taches"] * l["taux_termine"] / 100)

    plus_actif = max(lignes, key=activite)
    moyenne_taux = sum(l["taux_termine"] for l in lignes) / len(lignes)

    print("\n===== Résumé =====")
    print(f"Utilisateur le plus actif     : {plus_actif['nom']} (score {activite(plus_actif)})")
    print(f"Taux moyen de tâches terminées : {moyenne_taux:.1f} %")
    print(f"Requêtes HTTP envoyées         : {api.nb_requetes}")


def main():
    parser = argparse.ArgumentParser(description="Rapport d'activité JSONPlaceholder")
    parser.add_argument("--user", type=int, help="id d'un seul utilisateur")
    parser.add_argument("--format", choices=["csv", "json"], help="un seul format d'export")
    args = parser.parse_args()

    try:
        lignes = construire_rapport()
    except api.APIIndisponible as erreur:
        print(f"Impossible de générer le rapport : {erreur}")
        sys.exit(1)

    if args.user is not None:
        lignes = [l for l in lignes if l["id"] == args.user]
        if not lignes:
            print(f"Aucun utilisateur avec l'id {args.user}.")
            sys.exit(1)

    if args.format in (None, "csv"):
        exporter_csv(lignes)
    if args.format in (None, "json"):
        exporter_json(lignes)

    afficher_resume(lignes)


if __name__ == "__main__":
    main()
