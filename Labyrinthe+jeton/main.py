import random

# Dimensions du labyrinthe
N = 10

# Directions : Haut, Bas, Gauche, Droite
DIRECTIONS = {
    0: (-1, 0),
    1: (1, 0),
    2: (0, -1),
    3: (0, 1)
}

# Coordonnées des murs (ligne, colonne)
# À compléter selon les cases grises de la figure.
MURS = {
    # Exemple : (0, 1), (0, 4)
}

DEPART = (0, 0)
SORTIE = (9, 9)

TAILLE = 100
POPULATION = 100
GENERATIONS = 300
TAUX_MUTATION = 0.1


# 1. Création d'un individu
def creer_individu():
    return [random.randint(0, 3) for _ in range(TAILLE)]


# 2. Évaluation d'un individu
def fitness(individu):
    position = DEPART
    visites = {DEPART}

    murs = 0
    revisites = 0
    valides = 0

    for gene in individu:
        dx, dy = DIRECTIONS[gene]

        nouvelle_position = (
            position[0] + dx,
            position[1] + dy
        )

        x, y = nouvelle_position

        # Vérifier les limites
        if not (0 <= x < N and 0 <= y < N):
            murs += 1
            continue

        # Vérifier les murs
        if nouvelle_position in MURS:
            murs += 1
            continue

        position = nouvelle_position
        valides += 1

        if position in visites:
            revisites += 1
        else:
            visites.add(position)

        # Sortie atteinte
        if position == SORTIE:
            break

    # Distance de Manhattan jusqu'à la sortie
    distance = abs(position[0] - SORTIE[0]) + abs(
        position[1] - SORTIE[1]
    )

    score = (
        1000 * (position == SORTIE)
        - 10 * distance
        + 2 * valides
        - 5 * murs
        - 3 * revisites
    )

    return score


# 3. Sélection par tournoi
def selection(population):
    candidats = random.sample(population, 3)

    return max(candidats, key=fitness)


# 4. Croisement en un point
def croisement(p1, p2):
    point = random.randint(1, TAILLE - 1)

    enfant1 = p1[:point] + p2[point:]
    enfant2 = p2[:point] + p1[point:]

    return enfant1, enfant2


# 5. Mutation
def mutation(individu):
    individu = individu.copy()

    if random.random() < TAUX_MUTATION:
        position = random.randint(0, TAILLE - 1)

        individu[position] = random.randint(0, 3)

    return individu


# 6. Algorithme génétique
def algorithme_genetique():

    population = [
        creer_individu()
        for _ in range(POPULATION)
    ]

    for generation in range(GENERATIONS):

        population.sort(key=fitness, reverse=True)

        meilleur = population[0]

        if fitness(meilleur) >= 1000:
            print("Sortie atteinte !")
            return meilleur

        nouvelle_population = []

        # Élitisme : garder le meilleur individu
        nouvelle_population.append(meilleur)

        while len(nouvelle_population) < POPULATION:

            p1 = selection(population)
            p2 = selection(population)

            e1, e2 = croisement(p1, p2)

            e1 = mutation(e1)
            e2 = mutation(e2)

            nouvelle_population.append(e1)

            if len(nouvelle_population) < POPULATION:
                nouvelle_population.append(e2)

        population = nouvelle_population

        print(
            "Génération :", generation,
            "Fitness :", fitness(meilleur)
        )

    return max(population, key=fitness)


# Exécution
solution = algorithme_genetique()
print("Meilleur chemin :", solution)