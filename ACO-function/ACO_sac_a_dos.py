import random
import numpy as np
from itertools import product

valeurs = [60, 100, 120, 80, 30, 70, 50, 90, 40, 110]   # Vi : valeur de l'objet i
poids = [10, 20, 30, 15, 5, 25, 12, 18, 8, 28]          # pi : poids de l'objet i
capacite = 70                                           # C : capacité du sac
nb_objets = len(valeurs)

# "Distance" entre deux objets : d(i, j) = pj / Vj
# (poids payé par unité de valeur gagnée en ajoutant l'objet j ;
#  plus d(i, j) est petit, plus l'objet j est intéressant)
distance_matrix = [
    [0 if i == j else poids[j] / valeurs[j] for j in range(nb_objets)]
    for i in range(nb_objets)
]

# Matrice des phéromones sur les arêtes entre les objets
pheromone_matrix = np.ones((nb_objets, nb_objets)) / 10  # Initialisation des niveaux de phéromones

# Paramètres de l'algorithme ACO (Ant Colony Optimization)
num_ants = 20
taux_evaporation = 0.1      # part de phéromone qui s'évapore à chaque itération
depot_pheromones = 1.0
alpha = 1.0                 # importance de la phéromone
beta = 2.0                  # importance de la visibilité 1/d(i, j)


# Fonction pour calculer la valeur totale d'un sac
def calculer_valeur_totale(sac):
    return sum(valeurs[i] for i in sac)


# Fonction pour calculer le poids total d'un sac
def calculer_poids_total(sac):
    return sum(poids[i] for i in sac)


# Fonction pour construire le sac d'une fourmi
def tour_de_fourmi():
    # La fourmi part d'un objet au hasard (qui doit tenir dans le sac)
    objets_possibles = [i for i in range(nb_objets) if poids[i] <= capacite]
    objet_depart = random.choice(objets_possibles)
    sac = [objet_depart]
    poids_restant = capacite - poids[objet_depart]

    while True:
        objet_actuel = sac[-1]
        probabilites = calculer_probabilites(objet_actuel, sac, poids_restant)
        if not probabilites:          # plus aucun objet ne tient dans le sac
            break
        prochain_objet = choisir_prochain_objet(probabilites)
        sac.append(prochain_objet)
        poids_restant -= poids[prochain_objet]
    return sac


# Fonction pour calculer les probabilités de choix depuis un objet
def calculer_probabilites(objet_actuel, sac, poids_restant):
    valeurs_pheromones = pheromone_matrix[objet_actuel]
    probabilites = []
    for objet in range(nb_objets):
        # on ne garde que les objets pas encore pris ET qui tiennent encore dans le sac
        if objet not in sac and poids[objet] <= poids_restant:
            distance = distance_matrix[objet_actuel][objet]
            pheromone = valeurs_pheromones[objet]
            probabilite = (pheromone ** alpha) * ((1 / distance) ** beta)
            probabilites.append((objet, probabilite))

    total_prob = sum(prob for _, prob in probabilites)
    probabilites = [(objet, prob / total_prob) for objet, prob in probabilites]
    return probabilites


# Fonction pour choisir le prochain objet en fonction des probabilités (roulette)
def choisir_prochain_objet(probabilites):
    rand = random.random()
    prob_cumulative = 0
    for objet, prob in probabilites:
        prob_cumulative += prob
        if rand <= prob_cumulative:
            return objet
    return probabilites[-1][0]        # sécurité contre les erreurs d'arrondi


# Fonction pour mettre à jour les niveaux de phéromones sur les arêtes
def mettre_a_jour_pheromones(sacs):
    # Évaporation
    for i in range(len(pheromone_matrix)):
        for j in range(len(pheromone_matrix[i])):
            pheromone_matrix[i][j] *= (1 - taux_evaporation)

    # Dépôt : plus la valeur du sac est grande, plus la fourmi dépose de phéromone
    # (dans le TSP on divisait par la distance car on minimisait ; ici on maximise)
    for sac in sacs:
        valeur = calculer_valeur_totale(sac)
        for i in range(len(sac) - 1):
            pheromone_matrix[sac[i]][sac[i + 1]] += depot_pheromones * valeur / sum(valeurs)
            pheromone_matrix[sac[i + 1]][sac[i]] += depot_pheromones * valeur / sum(valeurs)


# Fonction principale de l'ACO pour trouver le meilleur sac
def colonie_de_fourmis(nb_fourmis, nb_iterations):
    meilleur_sac = None
    meilleure_valeur = 0

    for iteration in range(nb_iterations):
        sacs_fourmis = [tour_de_fourmi() for _ in range(nb_fourmis)]
        mettre_a_jour_pheromones(sacs_fourmis)

        meilleur_sac_actuel = max(sacs_fourmis, key=lambda sac: calculer_valeur_totale(sac))
        meilleure_valeur_actuelle = calculer_valeur_totale(meilleur_sac_actuel)

        if meilleure_valeur_actuelle > meilleure_valeur:
            meilleur_sac = meilleur_sac_actuel
            meilleure_valeur = meilleure_valeur_actuelle

    return meilleur_sac


# Vérification : solution exacte par énumération des 2^n solutions (OK car n est petit)
def solution_exacte():
    meilleure_valeur, meilleur_x = 0, None
    for x in product([0, 1], repeat=nb_objets):
        p = sum(poids[i] * x[i] for i in range(nb_objets))
        v = sum(valeurs[i] * x[i] for i in range(nb_objets))
        if p <= capacite and v > meilleure_valeur:
            meilleure_valeur, meilleur_x = v, x
    return meilleur_x, meilleure_valeur


# Paramètres de l'ACO
nb_iterations_aco = 100

# Appliquer l'Algorithme de Colonie de Fourmis (ACO)
sac_final = colonie_de_fourmis(num_ants, nb_iterations_aco)

# Afficher les résultats
x_final = [1 if i in sac_final else 0 for i in range(nb_objets)]
print("Meilleur Sac (objets numérotés à partir de 1):", sorted(i + 1 for i in sac_final))
print("Représentation binaire:", x_final)
print("Poids Total:", calculer_poids_total(sac_final), "/ Capacité:", capacite)
print("Valeur Totale:", calculer_valeur_totale(sac_final))

x_opt, v_opt = solution_exacte()
print("\nVérification (énumération exacte): valeur optimale =", v_opt, ", x =", list(x_opt))
