"""Client en ligne de commande pour les articles de JSONPlaceholder.

Utilisation :
    python blog.py lire 5
    python blog.py creer "Titre" "Contenu"
    python blog.py modifier 5 "Nouveau titre"
    python blog.py supprimer 5
    """
import sys
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
HEADERS = {"Content-Type": "application/json; charset=UTF-8"}


def lire(post_id):
    r = requests.get(f"{BASE_URL}/posts/{post_id}")
    article = r.json()
    print(f"[{r.status_code}] Article {article['id']} : {article['title']}\n{article['body']}")


def creer(titre, contenu):
    r = requests.post(f"{BASE_URL}/posts", json={"title": titre, "body": contenu, "userId": 1}, headers=HEADERS)
    print(f"[{r.status_code}] Article créé avec l'id {r.json()['id']}")


def modifier(post_id, nouveau_titre):
    r = requests.patch(f"{BASE_URL}/posts/{post_id}", json={"title": nouveau_titre}, headers=HEADERS)
    print(f"[{r.status_code}] Nouveau titre : {r.json()['title']}")
    print("En-tête envoyé :", r.request.headers["Content-Type"])


def supprimer(post_id):
    r = requests.delete(f"{BASE_URL}/posts/{post_id}", headers=HEADERS)
    print(f"[{r.status_code}] Article {post_id} supprimé")


    # sys.argv = ['blog.py', 'commande', 'argument1', 'argument2', ...]
if len(sys.argv) < 3:
    print(__doc__)          # affiche le mode d'emploi en haut du fichier
    sys.exit(1)

commande = sys.argv[1]

if commande == "lire":
    lire(sys.argv[2])
elif commande == "creer" and len(sys.argv) == 4:
    creer(sys.argv[2], sys.argv[3])
elif commande == "modifier" and len(sys.argv) == 4:
    modifier(sys.argv[2], sys.argv[3])
elif commande == "supprimer":
    supprimer(sys.argv[2])
else:
    print("Commande inconnue ou arguments manquants.")
    print(__doc__)
    sys.exit(1)
    