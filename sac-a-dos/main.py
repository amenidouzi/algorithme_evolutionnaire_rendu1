
import math
import random

INF = 10**6
N = 8

# ---------- Donnees (matrice symetrique) ----------
ARCS = [
    (1, 2, 14), (1, 3, 15), (1, 8, 17),
    (2, 3, 13), (2, 4, 14), (2, 5, 20), (2, 8, 21),
    (3, 4, 11), (3, 5, 21), (3, 6, 17), (3, 7, 9), (3, 8, 9),
    (4, 5, 11), (4, 6, 10), (4, 7, 8), (4, 8, 20),
    (5, 6, 15), (5, 7, 18),
    (6, 7, 9),
    (7, 8, 13),
]
DIST = [[INF] * (N + 1) for _ in range(N + 1)]
for a, b, v in ARCS:
    DIST[a][b] = DIST[b][a] = v


def cout(tour):
    """Cout d'une tournee (liste de 8 villes, retour a la premiere)."""
    return sum(DIST[tour[i]][tour[(i + 1) % N]] for i in range(N))


def echange(tour, i, j):
    t = tour[:]
    t[i], t[j] = t[j], t[i]
    return t


# =====================================================
# 1) RECHERCHE TABOU
# =====================================================
def tabou(init, iterations=6, tenure=3, verbose=True):
    courant = init[:]
    meilleur, meilleur_cout = courant[:], cout(courant)
    liste_tabou = {}  # mouvement -> derniere iteration ou il est tabou

    for it in range(1, iterations + 1):
        # voisinage : echange de 2 villes (la ville de depart reste en position 0)
        voisins = []
        for i in range(1, N):
            for j in range(i + 1, N):
                v = echange(courant, i, j)
                mvt = tuple(sorted((courant[i], courant[j])))
                voisins.append((cout(v), mvt, v))
        voisins.sort(key=lambda x: (x[0], x[1]))

        choix = None
        for c, mvt, v in voisins:
            est_tabou = liste_tabou.get(mvt, 0) >= it
            if est_tabou and not c < meilleur_cout:  # aspiration
                continue
            choix = (c, mvt, v)
            break
        if choix is None:
            break
        c, mvt, courant = choix
        liste_tabou[mvt] = it + tenure
        if c < meilleur_cout:
            meilleur, meilleur_cout = courant[:], c
        if verbose:
            print(f"[Tabou] it={it} mvt={mvt} -> {courant} cout={c}")
    return meilleur, meilleur_cout


# =====================================================
# 2) RECUIT SIMULE
# =====================================================
def recuit(init, iterations=5, T0=20.0, alpha=0.8, verbose=True):
    courant = init[:]
    c_courant = cout(courant)
    meilleur, meilleur_cout = courant[:], c_courant
    T = T0

    for it in range(1, iterations + 1):
        i, j = random.sample(range(1, N), 2)
        voisin = echange(courant, i, j)
        c_voisin = cout(voisin)
        delta = c_voisin - c_courant
        p = 1.0 if delta <= 0 else math.exp(-delta / T)
        r = random.random()
        accepte = r < p
        if verbose:
            print(f"[Recuit] it={it} T={T:.2f} voisin={voisin} cout={c_voisin} "
                  f"delta={delta} p={min(p, 1):.3f} r={r:.3f} "
                  f"{'accepte' if accepte else 'rejete'}")
        if accepte:
            courant, c_courant = voisin, c_voisin
            if c_courant < meilleur_cout:
                meilleur, meilleur_cout = courant[:], c_courant
        T *= alpha  # variation (refroidissement geometrique) de T
    return meilleur, meilleur_cout


# =====================================================
# 3) ALGORITHME GENETIQUE
# =====================================================
def croisement_ox(p1, p2):
    """Croisement OX : segment de p1 conserve, le reste dans l'ordre de p2."""
    a, b = sorted(random.sample(range(1, N), 2))
    enfant = [None] * N
    enfant[0] = p1[0]
    enfant[a:b + 1] = p1[a:b + 1]
    reste = [v for v in p2 if v not in enfant]
    for k in range(N):
        if enfant[k] is None:
            enfant[k] = reste.pop(0)
    return enfant


def mutation(tour, pm=0.2):
    if random.random() < pm:
        i, j = random.sample(range(1, N), 2)
        return echange(tour, i, j)
    return tour


def selection_tournoi(pop, k=2):
    return min(random.sample(pop, k), key=cout)


def genetique(taille_pop=30, generations=100, pm=0.3, verbose=True):
    def individu():
        v = list(range(2, N + 1))
        random.shuffle(v)
        return [1] + v

    pop = [individu() for _ in range(taille_pop)]
    meilleur = min(pop, key=cout)

    for g in range(1, generations + 1):
        nouvelle = [meilleur[:]]  # elitisme
        while len(nouvelle) < taille_pop:
            p1, p2 = selection_tournoi(pop), selection_tournoi(pop)
            enfant = mutation(croisement_ox(p1, p2), pm)
            nouvelle.append(enfant)
        pop = nouvelle
        courant = min(pop, key=cout)
        if cout(courant) < cout(meilleur):
            meilleur = courant[:]
        if verbose and (g % 10 == 0 or g == 1):
            print(f"[Genetique] gen={g} meilleur={meilleur} cout={cout(meilleur)}")
    return meilleur, cout(meilleur)


# =====================================================
if __name__ == "__main__":
    random.seed(42)
    init = [1, 2, 3, 4, 5, 6, 7, 8]
    print("Solution initiale :", init, "cout =", cout(init))

    print("\n--- 1. Tabou ---")
    t, ct = tabou(init)
    print("Meilleur tabou :", t + [t[0]], ct)

    print("\n--- 2. Recuit simule ---")
    s, cs = recuit(init)
    print("Meilleur recuit :", s + [s[0]], cs)

    print("\n--- 2bis. Recuit simule (plus d'iterations : 3000, T0=30, alpha=0.998) ---")
    s2, cs2 = recuit(init, iterations=3000, T0=30, alpha=0.998, verbose=False)
    print("Meilleur recuit :", s2 + [s2[0]], cs2)

    print("\n--- 3. Genetique ---")
    g, cg = genetique()
    print("Meilleur genetique :", g + [g[0]], cg)