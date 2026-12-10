"""Exercice 1 : première requête GET sur JSONPlaceholder."""
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


# --- 1. Exécuter le code de départ et identifier le type renvoyé ---
reponse = requests.get(f"{BASE_URL}/users/1")
print("Code de retour :", reponse.status_code)
print("Type de reponse.json() :", type(reponse.json()))   # <class 'dict'>


# --- 2. Afficher uniquement le nom, l'e-mail et la ville de l'utilisateur 1 ---
user = reponse.json()
print("Nom   :", user["name"])
print("Email :", user["email"])
print("Ville :", user["address"]["city"])    # la ville est rangée dans un sous-dictionnaire


# --- 3. Fonction get_user(user_id) ---
def get_user(user_id):
    """Renvoie le dictionnaire de l'utilisateur dont l'id est user_id."""
    reponse = requests.get(f"{BASE_URL}/users/{user_id}")
    return reponse.json()


print(get_user(2)["name"])   # test rapide : Ervin Howell


# --- 4. Lister tous les utilisateurs : [id] Nom – entreprise ---
users = requests.get(f"{BASE_URL}/users").json()     # une LISTE de dictionnaires
for u in users:
    print(f"[{u['id']}] {u['name']} – {u['company']['name']}")