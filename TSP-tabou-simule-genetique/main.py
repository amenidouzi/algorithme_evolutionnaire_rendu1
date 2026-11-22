import math
import random
from collections import deque

# ---------- Donnees (exemple : a remplacer par celles de l'enonce) ----------
LABY = [
    [0, 0, 1, 0, 0, 0, 0],
    [1, 0, 1, 0, 1, 1, 0],
    [0, 0, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 0, 1, 0],
    [0, 0, 0, 1, 0, 0, 0],
    [1, 1, 0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0],
]
DEPART = (0, 0)
ARRIVEE = (6, 6)
L = 16                      # longueur de la suite de deplacements (>= plus court chemin)

NB_L, NB_C = len(LABY), len(LABY[0])
MOUVEMENTS = {"H": (-1, 0), "B": (1, 0), "G": (0, -1), "D": (0, 1)}
DIRS = list(MOUVEMENTS)


def libre(p):
    r, c = p
    return 0 <= r < NB_L and 0 <= c < NB_C and LABY[r][c] == 0


# Distance (BFS) de chaque case libre jusqu'a l'arrivee : sert a mesurer "a quel point on est proche".
def distances_vers_arrivee():
    dist = {ARRIVEE: 0}
    file = deque([ARRIVEE])
    while file:
        p = file.popleft()
        for dr, dc in MOUVEMENTS.values():
            q = (p[0] + dr, p[1] + dc)
            if libre(q) and q not in dist:
                dist[q] = dist[p] + 1
                file.append(q)
    return dist


DIST = distances_vers_arrivee()


def parcours(sol):
    """Execute la suite de mouvements. Retourne (position finale, nb de pas utilises)."""
    pos, _, pas = parcours_detail(sol)
    return pos, pas


def parcours_detail(sol):
    """Retourne (position finale, nb de collisions avec un mur, nb de pas utilises)."""
    pos, collisions = DEPART, 0
    for k, m in enumerate(sol):
        if pos == ARRIVEE:
            return pos, collisions, k
        dr, dc = MOUVEMENTS[m]
        nouv = (pos[0] + dr, pos[1] + dc)
        if libre(nouv):
            pos = nouv
        else:
            collisions += 1
    return pos, collisions, len(sol)


def cout(sol):
    """A minimiser : 10 x distance restante + 3 x collisions avec un mur + nombre de pas utilises."""
    pos, collisions, pas = parcours_detail(sol)
    return 10 * DIST.get(pos, 999) + 3 * collisions + pas


def solution_aleatoire():
    return [random.choice(DIRS) for _ in range(L)]


def chemin(sol):
    pos, pts = DEPART, [DEPART]
    for m in sol:
        if pos == ARRIVEE:
            break
        dr, dc = MOUVEMENTS[m]
        nouv = (pos[0] + dr, pos[1] + dc)
        if libre(nouv):
            pos = nouv
            pts.append(pos)
    return pts


# =========================================
# 1) RECHERCHE TABOU
# =========================================
def tabou(iterations=200, tenure=10, verbose=True):
    """Voisin = changer UN deplacement. Liste tabou : positions recemment modifiees."""
    courant = solution_aleatoire()
    meilleur, meilleur_cout = courant[:], cout(courant)
    liste_tabou = {}                       # position modifiee -> iteration de fin

    for it in range(1, iterations + 1):
        voisins = []
        for i in range(L):
            for d in DIRS:
                if d != courant[i]:
                    v = courant[:]
                    v[i] = d
                    voisins.append((cout(v), i, v))
        voisins.sort(key=lambda x: x[0])

        for c, i, v in voisins:            # meilleur voisin non tabou
            if liste_tabou.get(i, 0) >= it and not c < meilleur_cout:   # aspiration
                continue
            break
        courant = v
        liste_tabou[i] = it + tenure
        if c < meilleur_cout:
            meilleur, meilleur_cout = courant[:], c
        if verbose and (it <= 3 or it % 20 == 0):
            print(f"[Tabou] it={it} cout courant={c} meilleur={meilleur_cout}")
        if parcours(meilleur)[0] == ARRIVEE:   # arrivee atteinte
            break
    return meilleur, meilleur_cout


# =========================================
# 2) RECUIT SIMULE
# =========================================
def recuit(iterations=3000, T0=30.0, alpha=0.998, verbose=True):
    courant = solution_aleatoire()
    c_courant = cout(courant)
    meilleur, meilleur_cout = courant[:], c_courant
    T = T0

    for it in range(1, iterations + 1):
        voisin = courant[:]
        i = random.randrange(L)
        voisin[i] = random.choice([d for d in DIRS if d != voisin[i]])
        c_voisin = cout(voisin)
        delta = c_voisin - c_courant
        if delta <= 0 or random.random() < math.exp(-delta / T):
            courant, c_courant = voisin, c_voisin
            if c_courant < meilleur_cout:
                meilleur, meilleur_cout = courant[:], c_courant
        T *= alpha
        if verbose and it % 500 == 0:
            print(f"[Recuit] it={it} T={T:.2f} cout courant={c_courant} meilleur={meilleur_cout}")
    return meilleur, meilleur_cout


# =========================================
# 3) ALGORITHME GENETIQUE
# =========================================
def selection_tournoi(pop, k=3):
    return min(random.sample(pop, k), key=cout)


def croisement(p1, p2):
    c = random.randint(1, L - 1)           # croisement a 1 point
    return p1[:c] + p2[c:], p2[:c] + p1[c:]


def mutation(sol, pm=0.05):
    return [random.choice(DIRS) if random.random() < pm else m for m in sol]


def genetique(taille_pop=60, generations=100, pc=0.8, pm=0.05, verbose=True):
    pop = [solution_aleatoire() for _ in range(taille_pop)]
    meilleur = min(pop, key=cout)

    for g in range(1, generations + 1):
        nouvelle = [meilleur[:]]           # elitisme
        while len(nouvelle) < taille_pop:
            p1, p2 = selection_tournoi(pop), selection_tournoi(pop)
            e1, e2 = croisement(p1, p2) if random.random() < pc else (p1[:], p2[:])
            nouvelle += [mutation(e1, pm), mutation(e2, pm)]
        pop = nouvelle[:taille_pop]
        courant = min(pop, key=cout)
        if cout(courant) < cout(meilleur):
            meilleur = courant[:]
        if verbose and (g == 1 or g % 20 == 0):
            print(f"[Genetique] gen={g} meilleur cout={cout(meilleur)}")
        if parcours(meilleur)[0] == ARRIVEE:
            break
    return meilleur, cout(meilleur)


def afficher(nom, sol, c):
    pos, pas = parcours(sol)
    ok = "ARRIVEE ATTEINTE" if pos == ARRIVEE else f"echec (position finale {pos})"
    print(f"{nom} : {''.join(sol)} | cout={c} | pas={pas} | {ok}")


if __name__ == "__main__":
    random.seed(3)
    print("Plus court chemin (BFS) :", DIST[DEPART], "pas, L =", L)

    print("\n--- 1. Tabou ---")
    s, c = tabou()
    afficher("Tabou", s, c)

    print("\n--- 2. Recuit simule ---")
    s, c = recuit()
    afficher("Recuit", s, c)

    print("\n--- 3. Genetique ---")
    s, c = genetique()
    afficher("Genetique", s, c)