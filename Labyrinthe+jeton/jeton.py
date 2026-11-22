import random

# Parametres
N = 5
K = 10
TAILLE_POP = 100
GENERATIONS = 500
TAUX_MUTATION = 0.2


# 1. Creation d'un individu
def creer_individu():
    individu = [0] * (N * N)

    positions = random.sample(range(N * N), K)

    for p in positions:
        individu[p] = 1

    return individu


# 2. Fonction Fitness
def fitness(individu):

    grille = [
        individu[i*N:(i+1)*N]
        for i in range(N)
    ]

    nb_impaires = 0

    # Verifier les lignes
    for ligne in grille:
        if sum(ligne) % 2 != 0:
            nb_impaires += 1

    # Verifier les colonnes
    for j in range(N):
        somme = sum(grille[i][j] for i in range(N))

        if somme % 2 != 0:
            nb_impaires += 1

    return 2 * N - nb_impaires


# 3. Reparation du chromosome
def reparer(individu):

    positions = [
        i for i in range(N*N)
        if individu[i] == 1
    ]

    positions_vides = [
        i for i in range(N*N)
        if individu[i] == 0
    ]

    # Trop de jetons
    while len(positions) > K:
        p = random.choice(positions)
        individu[p] = 0
        positions.remove(p)

    # Pas assez de jetons
    while len(positions) < K:
        p = random.choice(positions_vides)
        individu[p] = 1
        positions_vides.remove(p)

    return individu


# 4. Selection par tournoi
def selection(population):

    candidats = random.sample(population, 3)

    return max(candidats, key=fitness)


# 5. Croisement
def croisement(p1, p2):

    enfant = []

    for i in range(N*N):

        if random.random() < 0.5:
            enfant.append(p1[i])
        else:
            enfant.append(p2[i])

    return reparer(enfant)


# 6. Mutation par echange
def mutation(individu):

    individu = individu.copy()

    if random.random() < TAUX_MUTATION:

        occupes = [
            i for i in range(N*N)
            if individu[i] == 1
        ]

        vides = [
            i for i in range(N*N)
            if individu[i] == 0
        ]

        p1 = random.choice(occupes)
        p2 = random.choice(vides)

        individu[p1] = 0
        individu[p2] = 1

    return individu


# 7. Affichage de la grille
def afficher(individu):

    for i in range(N):
        print(individu[i*N:(i+1)*N])


# 8. Algorithme genetique
def algorithme_genetique():

    population = [
        creer_individu()
        for _ in range(TAILLE_POP)
    ]

    for generation in range(GENERATIONS):

        population.sort(
            key=fitness,
            reverse=True
        )

        meilleur = population[0]

        print(
            "Generation:", generation,
            "Fitness:", fitness(meilleur)
        )

        # Condition d'arret
        if fitness(meilleur) == 2*N:

            print("\nSolution trouvee !")
            afficher(meilleur)

            return meilleur

        nouvelle_population = []

        # Elitisme
        nouvelle_population.append(meilleur.copy())

        while len(nouvelle_population) < TAILLE_POP:

            p1 = selection(population)
            p2 = selection(population)

            enfant = croisement(p1, p2)

            enfant = mutation(enfant)

            nouvelle_population.append(enfant)

        population = nouvelle_population

    print("Aucune solution trouvee dans les generations.")
    return None


# Execution
solution = algorithme_genetique()