"""Exercice 5 : gérer les erreurs (404, panne réseau, lenteur, 5xx)."""
import time
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 2      # délai maximal (en secondes) pour TOUTES les requêtes


# --- 1. Ressource introuvable : /users/999 ---
reponse = requests.get(f"{BASE_URL}/users/999", timeout=TIMEOUT)
print("Code :", reponse.status_code)     # 404
print("JSON :", reponse.json())          # {}  (objet vide)


# --- 2. get_user robuste : None si l'utilisateur n'existe pas ---
def get_user(user_id):
    """Renvoie le dictionnaire de l'utilisateur, ou None en cas d'erreur."""
    try:
        reponse = requests.get(f"{BASE_URL}/users/{user_id}", timeout=TIMEOUT)
        reponse.raise_for_status()       # lève HTTPError si le code est 4xx ou 5xx
        return reponse.json()
    except requests.exceptions.HTTPError:
        print(f"Utilisateur {user_id} introuvable (code {reponse.status_code}).")
        return None
    except requests.exceptions.ConnectionError:
        print("Serveur injoignable : vérifiez votre connexion.")
        return None
    except requests.exceptions.Timeout:
        print(f"Le serveur n'a pas répondu en moins de {TIMEOUT} s.")
        return None


print("\nget_user(1)   :", get_user(1)["name"])
print("get_user(999) :", get_user(999))


    # --- 3. Simuler une panne réseau ---
try:
    requests.get("https://jsonplaceholder.invalid/users", timeout=TIMEOUT)
except requests.exceptions.ConnectionError:
    print("\nConnectionError interceptée : l'adresse est injoignable.")


# --- 4. Simuler une réponse trop lente ---
try:
    # un délai minuscule pour forcer le dépassement
    requests.get(f"{BASE_URL}/users", timeout=0.001)
except requests.exceptions.Timeout:
    print("Timeout intercepté : le serveur a mis trop de temps à répondre.")


# --- 5. appel_api : réessais avec attente croissante ---
def appel_api(url, tentatives=3):
    """Appelle url et renvoie le JSON.

    Réessaie en cas d'erreur réseau, de timeout ou de code 5xx,
    en attendant 1 s, puis 2 s, puis 4 s… entre les essais.
    Ne réessaie pas sur une erreur 4xx (ex. 404) : réessayer ne changerait rien.
    Renvoie None si tous les essais échouent.
    """
    for essai in range(tentatives):
        try:
            reponse = requests.get(url, timeout=TIMEOUT)

            if reponse.status_code >= 500:                 # erreur serveur -> on réessaie
                raise requests.exceptions.HTTPError(f"Erreur serveur {reponse.status_code}")

            if reponse.status_code >= 400:                 # erreur client -> on abandonne
                print(f"Erreur {reponse.status_code} sur {url} : pas de nouvel essai.")
                return None

            return reponse.json()                          # succès

        except (requests.exceptions.ConnectionError,
        requests.exceptions.Timeout,
        requests.exceptions.HTTPError) as erreur:
            attente = 2 ** essai                           # 1, 2, 4, 8…
            print(f"Essai {essai + 1}/{tentatives} échoué ({type(erreur).__name__}).", end=" ")
            if essai < tentatives - 1:
                print(f"Nouvel essai dans {attente} s.")
                time.sleep(attente)
            else:
                print("Abandon.")
                return None


print("\nTest 1 : URL valide")
print(len(appel_api(f"{BASE_URL}/users")), "utilisateurs reçus")

print("\nTest 2 : 404 (pas de nouvel essai)")
appel_api(f"{BASE_URL}/users/999")

print("\nTest 3 : serveur injoignable (3 essais, attentes 1 s puis 2 s)")
appel_api("https://jsonplaceholder.invalid/users")

""" Situation	            Exception ou code	                                                        Réaction du script
    Ressource introuvable	code 404 → requests.exceptions.HTTPError (levée par raise_for_status())	    Message clair, la fonction renvoie None. Pas de nouvel essai : la ressource n'existera pas davantage dans 2 secondes.
    Serveur injoignable	    requests.exceptions.ConnectionError	                                        Message « serveur injoignable ». appel_api réessaie avec une attente croissante (1 s, 2 s, 4 s), puis abandonne et renvoie None.
    Réponse trop lente	    requests.exceptions.Timeout (délai timeout=2 dépassé)	                    Message de dépassement de délai. Nouvel essai avec attente croissante, puis abandon.
    Erreur serveur	        code 5xx (500, 502, 503…) → HTTPError	                                    Nouvel essai avec attente croissante : la panne est souvent temporaire. Abandon après le dernier essai.
"""