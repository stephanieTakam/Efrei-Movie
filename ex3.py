"""Exercice 3 : combiner plusieurs ressources.

"""
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"

# --- Chargement : une requête par route ---
users = requests.get(f"{BASE_URL}/users").json()          # 10 utilisateurs
posts = requests.get(f"{BASE_URL}/posts").json()          # 100 articles
comments = requests.get(f"{BASE_URL}/comments").json()    # 500 commentaires

# --- Index pour retrouver vite les éléments (comme une clé en base de données) ---
users_par_id = {u["id"]: u for u in users}                # {1: {...Leanne...}, 2: {...}}
posts_par_id = {p["id"]: p for p in posts}

nb_comments_par_post = {}                                 # {postId: nombre de commentaires}
for c in comments:
    nb_comments_par_post[c["postId"]] = nb_comments_par_post.get(c["postId"], 0) + 1


    # --- 1. afficher_article(post_id) ---
def afficher_article(post_id):
    """Affiche le titre, l'auteur et le nombre de commentaires d'un article."""
    article = posts_par_id[post_id]
    auteur = users_par_id[article["userId"]]               # jointure post -> user
    print(f"Titre   : {article['title']}")
    print(f"Auteur  : {auteur['name']}")
    print(f"Comment.: {nb_comments_par_post.get(post_id, 0)}")


afficher_article(1)


    # --- 2. Utilisateur dont les articles ont reçu le plus de commentaires ---
total_par_user = {}                                       # {userId: total de commentaires reçus}
for p in posts:
    uid = p["userId"]
    total_par_user[uid] = total_par_user.get(uid, 0) + nb_comments_par_post.get(p["id"], 0)

    meilleur_id = max(total_par_user, key=total_par_user.get)
    print(f"\nPlus commenté : {users_par_id[meilleur_id]['name']} ({total_par_user[meilleur_id]} commentaires)")

        # Remarque : dans JSONPlaceholder, chaque article a 5 commentaires et chaque utilisateur
        # 10 articles, donc tous les utilisateurs sont à égalité (50). max() renvoie le premier.
    ex_aequo = [users_par_id[u]["name"] for u, t in total_par_user.items() if t == total_par_user[meilleur_id]]
    print(f"Ex aequo : {len(ex_aequo)} utilisateurs à {total_par_user[meilleur_id]} commentaires")


        # --- 3. Domaines e-mail des personnes ayant commenté les articles de l'utilisateur 1 ---
    ids_articles_user1 = {p["id"] for p in posts if p["userId"] == 1}       # un ensemble d'ids
    domaines = {c["email"].split("@")[1] for c in comments if c["postId"] in ids_articles_user1}
    print("\nDomaines des commentateurs de l'utilisateur 1 :")
    for d in sorted(domaines):
        print(" ", d)