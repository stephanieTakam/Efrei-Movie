"""Exercice 2 : paramètres de requête et filtrage."""
import time
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


# --- 1. Afficher l'URL réellement appelée ---
reponse = requests.get(f"{BASE_URL}/todos", params={"userId": 3, "completed": "true"})
print("URL appelée :", reponse.url)
# -> https://jsonplaceholder.typicode.com/todos?userId=3&completed=true


# --- 2. Tâches de l'utilisateur 5 : terminées / non terminées ---
taches = requests.get(f"{BASE_URL}/todos", params={"userId": 5}).json()
terminees = sum(1 for t in taches if t["completed"])
non_terminees = len(taches) - terminees
print(f"\nUtilisateur 5 : {terminees} terminées, {non_terminees} non terminées (total {len(taches)})")


# --- 3a. Pourcentage par utilisateur : une requête filtrée par utilisateur (10 appels) ---
print("\nMéthode a) 10 requêtes filtrées")
debut = time.perf_counter()
for user_id in range(1, 11):
    taches_user = requests.get(f"{BASE_URL}/todos", params={"userId": user_id}).json()
    nb_ok = sum(1 for t in taches_user if t["completed"])
    print(f"  Utilisateur {user_id:>2} : {nb_ok / len(taches_user) * 100:.1f} %")
    duree_a = time.perf_counter() - debut


    # --- 3b. Même calcul : une seule requête, puis regroupement en Python ---
    print("\nMéthode b) 1 requête + regroupement")
    debut = time.perf_counter()
    toutes = requests.get(f"{BASE_URL}/todos").json()      # les 200 tâches d'un coup

    stats = {}   # {userId: [nb_terminees, nb_total]}
    for t in toutes:
        uid = t["userId"]
        if uid not in stats:
            stats[uid] = [0, 0]
            stats[uid][1] += 1                 # une tâche de plus
            if t["completed"]:
                stats[uid][0] += 1             # une tâche terminée de plus

                for uid in sorted(stats):
                    nb_ok, total = stats[uid]
                    print(f"  Utilisateur {uid:>2} : {nb_ok / total * 100:.1f} %")
                    duree_b = time.perf_counter() - debut


                    print(f"\nTemps méthode a) : {duree_a:.2f} s")
                    print(f"Temps méthode b) : {duree_b:.2f} s")
                    # Explication : chaque requête HTTP a un coût fixe (connexion, aller-retour réseau,
                    # attente du serveur) bien plus élevé que le traitement des données en Python.
                    # La méthode a) paie ce coût 10 fois, la méthode b) une seule fois : elle est donc
                    # nettement plus rapide, même si elle télécharge plus de données d'un coup.


                    # --- 4. Pagination : articles 11 à 20 (page 2, 10 par page) ---
                    print("\nArticles 11 à 20 :")
                    articles = requests.get(f"{BASE_URL}/posts", params={"_limit": 10, "_page": 2}).json()
                    for a in articles:
                        print(f"  [{a['id']}] {a['title']}")