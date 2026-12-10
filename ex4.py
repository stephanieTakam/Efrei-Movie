"""Exercice 4 : créer, modifier, supprimer (POST, PUT, PATCH, DELETE)."""
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
HEADERS = {"Content-Type": "application/json; charset=UTF-8"}   # question 5 : en-tête explicite


# --- 1. Créer un article avec POST ---
nouvel_article = {"title": "Mon titre", "body": "Mon contenu", "userId": 1}
reponse = requests.post(f"{BASE_URL}/posts", json=nouvel_article, headers=HEADERS)
print("POST   → code :", reponse.status_code)       # 201
print("         id attribué :", reponse.json()["id"])   # 101
print("         en-têtes envoyés :", reponse.request.headers["Content-Type"])
# 201 Created et non 200 OK : la requête a CRÉÉ une nouvelle ressource sur le serveur.


# --- 2a. Remplacer entièrement l'article 1 avec PUT (on n'envoie que le titre) ---
reponse_put = requests.put(f"{BASE_URL}/posts/1", json={"title": "Titre remplacé"}, headers=HEADERS)
print("\nPUT    → code :", reponse_put.status_code)
print("         réponse :", reponse_put.json())
# -> {'title': 'Titre remplacé', 'id': 1}   : body et userId ont DISPARU


# --- 2b. Modifier seulement le titre avec PATCH ---
reponse_patch = requests.patch(f"{BASE_URL}/posts/1", json={"title": "Titre modifié"}, headers=HEADERS)
print("\nPATCH  → code :", reponse_patch.status_code)
print("         réponse :", reponse_patch.json())
# -> {'userId': 1, 'id': 1, 'title': 'Titre modifié', 'body': '...'} : les autres champs sont CONSERVÉS


# --- 3. Supprimer l'article 1 avec DELETE ---
reponse_delete = requests.delete(f"{BASE_URL}/posts/1", headers=HEADERS)
print("\nDELETE → code :", reponse_delete.status_code)   # 200
print("         corps :", reponse_delete.json())          # {}  (objet vide)

"""a. On obtient 201 Created. Ce code indique que la requête a réussi et qu'une nouvelle ressource a été créée sur le serveur.
200 OK signifie simplement "succès", sans création. Le serveur renvoie aussi l'id attribué au nouvel article.

b. PUT remplace toute la ressource par ce qu'on envoie. Si on n'envoie que le titre, les champs body et userId disparaissent de la réponse.
PATCH modifie partiellement : seul le titre change, les autres champs sont conservés.

c. DELETE renvoie 200 OK et un corps vide ({}). Le serveur a supprimé la ressource, donc il n'y a plus rien à renvoyer.
"""