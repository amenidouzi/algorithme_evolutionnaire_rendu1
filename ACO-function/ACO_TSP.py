import random
import numpy as np
from itertools import permutations

# random.seed(42)   # décommenter pour avoir des résultats reproductibles

# ---------------------------------------------------------------
# Données : exercice 1 (4 villes A, B, C, D)
# AB=6, AC=5, AD=8, BC=4, BD=4, CD=5
# ---------------------------------------------------------------
villes = ['A', 'B', 'C', 'D']

# Matrice des distances entre les villes
distance_matrix = [
    [0, 6, 5, 8],
    [6, 0, 4, 4],
    [5, 4, 0, 5],
    [8, 4, 5, 0]
]
nb_villes = len(distance_matrix)

# Matrice des phéromones sur les arêtes entre les villes
pheromone_matrix = np.ones((nb_villes, nb_villes)) / 10  # Initialisation des niveaux de phéromones

# Paramètres de l'algorithme ACO (Ant Colony Optimization)
num_ants = 20
taux_evaporation = 0.1     # part de phéromone qui s'évapore à chaque itération
depot_pheromones = 20.0    # Q
alpha = 1.0                # importance de la phéromone
beta = 2.0                 # importance de la visibilité 1/distance


# Fonction pour calculer la distance totale d'un chemin (tour fermé)
def calculer_distance_totale(chemin):
    distance = 0
    for i in range(len(chemin) - 1):
        distance += distance_matrix[chemin[i]][chemin[i + 1]]
    distance += distance_matrix[chemin[-1]][chemin[0]]  # retour à la ville de départ
    return distance


# Fonction pour effectuer le tour d'une fourmi
def tour_de_fourmi():
    ville_depart = random.randint(0, nb_villes - 1)
    visite = set([ville_depart])
    chemin = [ville_depart]

    while len(visite) < nb_villes:
        ville_actuelle = chemin[-1]
        probabilites = calculer_probabilites(ville_actuelle, visite)
        prochaine_ville = choisir_prochaine_ville(probabilites)
        visite.add(prochaine_ville)
        chemin.append(prochaine_ville)
    return chemin


# Fonction pour calculer les probabilités de déplacement depuis une ville
def calculer_probabilites(ville_actuelle, visite):
    valeurs_pheromones = pheromone_matrix[ville_actuelle]
    probabilites = []
    for ville in range(nb_villes):
        if ville not in visite:
            distance = distance_matrix[ville_actuelle][ville]
            pheromone = valeurs_pheromones[ville]
            probabilite = (pheromone ** alpha) * ((1 / distance) ** beta)
            probabilites.append((ville, probabilite))

    total_prob = sum(prob for _, prob in probabilites)
    if total_prob == 0:   # sécurité : choix uniforme
        return [(ville, 1 / len(probabilites)) for ville, _ in probabilites]
    return [(ville, prob / total_prob) for ville, prob in probabilites]


# Fonction pour choisir la prochaine ville en fonction des probabilités (roulette)
def choisir_prochaine_ville(probabilites):
    rand = random.random()
    prob_cumulative = 0
    for ville, prob in probabilites:
        prob_cumulative += prob
        if rand <= prob_cumulative:
            return ville
    return probabilites[-1][0]   # sécurité contre les erreurs d'arrondi


# Fonction pour mettre à jour les niveaux de phéromones sur les arêtes
def mettre_a_jour_pheromones(chemins):
    # Évaporation
    for i in range(len(pheromone_matrix)):
        for j in range(len(pheromone_matrix[i])):
            pheromone_matrix[i][j] *= (1 - taux_evaporation)

    # Dépôt : plus le chemin est court, plus on dépose de phéromone
    for chemin in chemins:
        distance = calculer_distance_totale(chemin)
        for i in range(len(chemin) - 1):
            pheromone_matrix[chemin[i]][chemin[i + 1]] += depot_pheromones / distance
            pheromone_matrix[chemin[i + 1]][chemin[i]] += depot_pheromones / distance  # graphe symétrique
        pheromone_matrix[chemin[-1]][chemin[0]] += depot_pheromones / distance
        pheromone_matrix[chemin[0]][chemin[-1]] += depot_pheromones / distance


# Fonction principale de l'ACO pour trouver le meilleur chemin
def colonie_de_fourmis(nb_fourmis, nb_iterations):
    meilleur_chemin = None
    meilleure_distance = float('inf')

    for iteration in range(nb_iterations):
        chemins_fourmis = [tour_de_fourmi() for _ in range(nb_fourmis)]
        mettre_a_jour_pheromones(chemins_fourmis)

        meilleur_chemin_actuel = min(chemins_fourmis, key=lambda chemin: calculer_distance_totale(chemin))
        meilleure_distance_actuelle = calculer_distance_totale(meilleur_chemin_actuel)

        if meilleure_distance_actuelle < meilleure_distance:
            meilleur_chemin = meilleur_chemin_actuel
            meilleure_distance = meilleure_distance_actuelle

    return meilleur_chemin


# Vérification : solution exacte en testant toutes les permutations (OK car n est petit)
def solution_exacte():
    meilleure_distance = float('inf')
    meilleur_chemin = None
    for reste in permutations(range(1, nb_villes)):
        chemin = [0] + list(reste)
        d = calculer_distance_totale(chemin)
        if d < meilleure_distance:
            meilleure_distance, meilleur_chemin = d, chemin
    return meilleur_chemin, meilleure_distance


# Paramètres de l'ACO
nb_iterations_aco = 100

# Appliquer l'Algorithme de Colonie de Fourmis (ACO)
chemin_final = colonie_de_fourmis(num_ants, nb_iterations_aco)

# Afficher les résultats
noms = [villes[v] for v in chemin_final] + [villes[chemin_final[0]]]
print("Meilleur Chemin:", " -> ".join(noms))
print("Distance Totale:", calculer_distance_totale(chemin_final))

chemin_opt, dist_opt = solution_exacte()
print("\nVérification (toutes les permutations): distance optimale =", dist_opt)
