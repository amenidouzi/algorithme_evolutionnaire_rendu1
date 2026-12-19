import numpy as np
from itertools import permutations

# np.random.seed(42)   # décommenter pour avoir des résultats reproductibles

# ---------------------------------------------------------------
# Données : exercice 1 (4 villes A, B, C, D)
# ---------------------------------------------------------------
villes = ['A', 'B', 'C', 'D']
D = np.array([
    [0, 6, 5, 8],
    [6, 0, 4, 4],
    [5, 4, 0, 5],
    [8, 4, 5, 0]
], dtype=float)
nb_villes = len(villes)


# ---------------------------------------------------------------
# Codage "clés aléatoires" (random keys)
# Le PSO travaille sur des nombres réels, mais un tour du TSP est une
# permutation de villes. Chaque particule est donc un vecteur de réels
# x = (x_0, ..., x_{n-1}) et on le décode en triant ses valeurs :
# la ville dont la clé est la plus petite est visitée en premier, etc.
# Exemple : x = [0.7, 0.1, 0.9, 0.4]  ->  ordre des villes [1, 3, 0, 2] = B, D, A, C
# ---------------------------------------------------------------
def decoder(x):
    return list(np.argsort(x))


def objective_function(x):
    # Longueur du tour (fermé) associé au vecteur x : à MINIMISER
    chemin = decoder(x)
    n = len(chemin)
    return sum(D[chemin[i], chemin[(i + 1) % n]] for i in range(n))


def pso(num_particles, num_iterations, inertia_weight_min, inertia_weight_max,
        cognitive_coeff, social_coeff, position_min, position_max,
        velocity_min, velocity_max, n):
    # Initialiser les positions et les vitesses des particules de manière aléatoire
    particles_position = np.random.uniform(position_min, position_max, size=(num_particles, n))
    particles_velocity = np.random.uniform(velocity_min, velocity_max, size=(num_particles, n))

    # Meilleurs personnels : positions et valeurs initiales
    personal_best_positions = particles_position.copy()
    personal_best_values = np.array([objective_function(p) for p in particles_position])

    # Meilleur global : la particule avec la plus petite valeur personnelle
    global_best_index = np.argmin(personal_best_values)
    global_best_position = personal_best_positions[global_best_index, :].copy()
    global_best_value = personal_best_values[global_best_index]

    for iteration in range(num_iterations):
        # Poids d'inertie qui diminue au cours des itérations (exploration puis exploitation)
        inertia_weight = inertia_weight_max - (inertia_weight_max - inertia_weight_min) * (iteration / num_iterations)

        for i in range(num_particles):
            r1, r2 = np.random.rand(), np.random.rand()

            # Mise à jour de la vitesse (équation du PSO)
            new_velocity = (inertia_weight * particles_velocity[i, :]
                            + cognitive_coeff * r1 * (personal_best_positions[i, :] - particles_position[i, :])
                            + social_coeff * r2 * (global_best_position - particles_position[i, :]))
            particles_velocity[i, :] = np.clip(new_velocity, velocity_min, velocity_max)

            # Mise à jour de la position
            particles_position[i, :] = np.clip(particles_position[i, :] + particles_velocity[i, :],
                                               position_min, position_max)

            # Mise à jour du meilleur personnel (position ET valeur)
            current_value = objective_function(particles_position[i, :])
            if current_value < personal_best_values[i]:
                personal_best_values[i] = current_value
                personal_best_positions[i, :] = particles_position[i, :]

                # Mise à jour du meilleur global
                if current_value < global_best_value:
                    global_best_value = current_value
                    global_best_position = particles_position[i, :].copy()

    return global_best_position, global_best_value


# Vérification : solution exacte en testant toutes les permutations (OK car n est petit)
def solution_exacte():
    meilleure_distance = float('inf')
    for reste in permutations(range(1, nb_villes)):
        chemin = [0] + list(reste)
        d = sum(D[chemin[i], chemin[(i + 1) % nb_villes]] for i in range(nb_villes))
        meilleure_distance = min(meilleure_distance, d)
    return meilleure_distance


# Définir les paramètres pour l'algorithme PSO
num_particles = 30
num_iterations = 100
inertia_weight_min = 0.4
inertia_weight_max = 0.9
cognitive_coeff = 2.0
social_coeff = 2.0
position_min, position_max = 0.0, 1.0
velocity_min, velocity_max = -0.2, 0.2
n = nb_villes   # dimension d'une particule = nombre de villes

# Exécuter l'algorithme PSO avec les paramètres spécifiés
best_solution, best_value = pso(num_particles, num_iterations,
                                inertia_weight_min, inertia_weight_max,
                                cognitive_coeff, social_coeff,
                                position_min, position_max,
                                velocity_min, velocity_max, n)

# Afficher les résultats
chemin = decoder(best_solution)
noms = [villes[v] for v in chemin] + [villes[chemin[0]]]
print("Meilleure solution trouvée (clés) :", np.round(best_solution, 3))
print("Meilleur chemin :", " -> ".join(noms))
print("Meilleure valeur trouvée (distance totale) :", best_value)
print("\nVérification (toutes les permutations) : distance optimale =", solution_exacte())
