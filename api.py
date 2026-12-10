"""Module api.py : fonctions d'appel à JSONPlaceholder.

Regroupe la gestion des erreurs de l'exercice 5 (timeout, réessais, 404)
et compte le nombre de requêtes HTTP envoyées.
"""
import time
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 2
nb_requetes = 0          # compteur global, lu par rapport.py


class APIIndisponible(Exception):
    """Levée quand l'API reste injoignable après tous les essais."""


def appel_api(route, tentatives=3):
    """Appelle BASE_URL + route et renvoie le JSON.

    Réessaie (attente 1 s, 2 s, 4 s…) en cas d'erreur réseau, de timeout ou de 5xx.
    Ne réessaie pas sur une erreur 4xx.
    Lève APIIndisponible si tous les essais échouent.
    """
    global nb_requetes
    url = f"{BASE_URL}{route}"

    for essai in range(tentatives):
        try:
            nb_requetes += 1
            reponse = requests.get(url, timeout=TIMEOUT)

            if reponse.status_code >= 500:
                raise requests.exceptions.HTTPError(f"erreur serveur {reponse.status_code}")
            if reponse.status_code >= 400:
                raise APIIndisponible(f"{url} : erreur {reponse.status_code}")

            return reponse.json()

        except (requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
                requests.exceptions.HTTPError) as erreur:
            if essai < tentatives - 1:
                attente = 2 ** essai
                print(f"  {url} : {type(erreur).__name__}, nouvel essai dans {attente} s…")
                time.sleep(attente)

    raise APIIndisponible(f"{url} injoignable après {tentatives} essais")
