
import random

# =====================================================
# DATA NPC DAN KONDISI PERMAINAN
# =====================================================

class NPC:
    def __init__(self):
        self.hp = 100
        self.ammo = 10
        self.medkit = 2
        self.enemy_distance = 15

    def show_status(self):
        print(
            f"HP: {self.hp} | "
            f"Amunisi: {self.ammo} | "
            f"Medkit: {self.medkit} | "
            f"Jarak Musuh: {self.enemy_distance}"
        )

    def update(self, action):
        if action == "ATTACK":
            if self.ammo > 0:
                self.ammo -= 1
                print("NPC menyerang musuh.")
            else:
                print("Amunisi habis!")

        elif action == "HEAL":
            if self.medkit > 0:
                self.hp = min(100, self.hp + 30)
                self.medkit -= 1
                print("NPC menggunakan medkit.")
            else:
                print("Medkit habis!")

        elif action == "RETREAT":
            self.enemy_distance += 10
            print("NPC mundur menjauhi musuh.")

        elif action == "EXPLORE":
            self.enemy_distance = max(
                1, self.enemy_distance - 2
            )
            print("NPC menjelajahi area.")

        # Perubahan kondisi permainan
        if self.enemy_distance <= 10:
            self.hp = max(0, self.hp - 10)

        if self.enemy_distance > 10:
            self.hp = max(0, self.hp - 3)

        # Jarak musuh berubah secara acak
        self.enemy_distance = max(
            1, self.enemy_distance + random.randint(-3, 3)
        )


# =====================================================
# 1. DECISION TREE
# =====================================================

def decision_tree(npc):
    print("\n--- DECISION TREE ---")

    if npc.hp <= 30:
        if npc.medkit > 0:
            action = "HEAL"
        else:
            action = "RETREAT"

    elif npc.enemy_distance <= 10:
        if npc.ammo > 0:
            action = "ATTACK"
        else:
            action = "RETREAT"

    elif npc.ammo <= 2:
        action = "RETREAT"

    else:
        action = "EXPLORE"

    print("Keputusan NPC:", action)
    return action


# =====================================================
# 2. BEHAVIOUR TREE
# =====================================================

SUCCESS = "SUCCESS"
FAILURE = "FAILURE"

class Node:
    def execute(self, npc):
        pass


class Condition(Node):
    def __init__(self, condition):
        self.condition = condition

    def execute(self, npc):
        if self.condition(npc):
            return SUCCESS
        return FAILURE


class Action(Node):
    def __init__(self, action_name):
        self.action_name = action_name

    def execute(self, npc):
        print("Aksi:", self.action_name)
        return self.action_name


class Sequence(Node):
    def __init__(self, children):
        self.children = children

    def execute(self, npc):
        for child in self.children:
            result = child.execute(npc)

            if result != SUCCESS:
                return FAILURE

        return SUCCESS


class Selector(Node):
    def __init__(self, children):
        self.children = children

    def execute(self, npc):
        for child in self.children:
            result = child.execute(npc)

            if result != FAILURE:
                return result

        return FAILURE


def behaviour_tree(npc):
    print("\n--- BEHAVIOUR TREE ---")

    # Prioritas 1: Memulihkan HP
    heal = Sequence([
        Condition(lambda n: n.hp <= 30),
        Condition(lambda n: n.medkit > 0),
        Action("HEAL")
    ])

    # Prioritas 2: Mundur jika kondisi berbahaya
    retreat = Sequence([
        Condition(
            lambda n: n.enemy_distance <= 10
            and (n.hp <= 50 or n.ammo == 0)
        ),
        Action("RETREAT")
    ])

    # Prioritas 3: Menyerang musuh
    attack = Sequence([
        Condition(
            lambda n: n.enemy_distance <= 10
            and n.ammo > 0
        ),
        Action("ATTACK")
    ])

    # Prioritas 4: Menjelajahi area
    explore = Action("EXPLORE")

    tree = Selector([
        heal,
        retreat,
        attack,
        explore
    ])

    result = tree.execute(npc)

    if result in ["HEAL", "RETREAT", "ATTACK", "EXPLORE"]:
        print("Keputusan NPC:", result)
        return result

    print("Keputusan NPC: EXPLORE")
    return "EXPLORE"


# =====================================================
# 3. FUZZY LOGIC
# =====================================================

def fuzzy_low(value, full, zero):
    if value <= full:
        return 1.0
    if value >= zero:
        return 0.0
    return (zero - value) / (zero - full)


def fuzzy_high(value, zero, full):
    if value <= zero:
        return 0.0
    if value >= full:
        return 1.0
    return (value - zero) / (full - zero)


def fuzzy_logic(npc):
    print("\n--- FUZZY LOGIC ---")

    # Fuzzifikasi kondisi NPC
    hp_low = fuzzy_low(npc.hp, 30, 60)
    hp_high = fuzzy_high(npc.hp, 50, 90)

    enemy_near = fuzzy_low(
        npc.enemy_distance, 5, 20
    )

    enemy_far = fuzzy_high(
        npc.enemy_distance, 10, 25
    )

    ammo_low = fuzzy_low(npc.ammo, 1, 5)

    # Derajat keanggotaan ditampilkan
    print("HP rendah:", round(hp_low, 2))
    print("HP tinggi:", round(hp_high, 2))
    print("Musuh dekat:", round(enemy_near, 2))
    print("Musuh jauh:", round(enemy_far, 2))
    print("Amunisi rendah:", round(ammo_low, 2))

    # Inferensi menggunakan aturan fuzzy
    scores = {
        "HEAL": min(hp_low, 1.0 if npc.medkit > 0 else 0.0),
        "RETREAT": max(
            min(hp_low, enemy_near),
            min(ammo_low, enemy_near)
        ),
        "ATTACK": min(
            hp_high,
            enemy_near,
            1.0 - ammo_low
        ),
        "EXPLORE": enemy_far
    }

    # Defuzzifikasi sederhana:
    # memilih aksi dengan nilai aktivasi tertinggi
    action = max(scores, key=scores.get)

    print("Nilai setiap keputusan:")
    for name, score in scores.items():
        print(name, ":", round(score, 2))

    print("Keputusan NPC:", action)
    return action


# =====================================================
# 4. MARKOV SYSTEMS
# =====================================================

def markov_systems(npc, current_state):
    print("\n--- MARKOV SYSTEMS ---")

    # Matriks probabilitas perpindahan state
    transition_matrix = {
        "EXPLORE": {
            "EXPLORE": 0.50,
            "ATTACK": 0.30,
            "HEAL": 0.10,
            "RETREAT": 0.10
        },

        "ATTACK": {
            "EXPLORE": 0.10,
            "ATTACK": 0.50,
            "HEAL": 0.20,
            "RETREAT": 0.20
        },

        "HEAL": {
            "EXPLORE": 0.30,
            "ATTACK": 0.20,
            "HEAL": 0.30,
            "RETREAT": 0.20
        },

        "RETREAT": {
            "EXPLORE": 0.40,
            "ATTACK": 0.10,
            "HEAL": 0.20,
            "RETREAT": 0.30
        }
    }

    # Penyesuaian state berdasarkan kondisi NPC
    if npc.hp <= 30:
        current_state = "HEAL" if npc.medkit > 0 else "RETREAT"

    elif npc.enemy_distance <= 10:
        if npc.hp <= 50 or npc.ammo == 0:
            current_state = "RETREAT"
        else:
            current_state = "ATTACK"

    elif npc.ammo <= 2:
        current_state = "RETREAT"

    print("State saat ini:", current_state)

    # Mengambil probabilitas dari matriks transisi
    probabilities = transition_matrix[current_state]

    states = list(probabilities.keys())
    weights = list(probabilities.values())

    # Pemilihan state berikutnya berdasarkan probabilitas
    next_state = random.choices(
        states,
        weights=weights,
        k=1
    )[0]

    print("State berikutnya:", next_state)

    return next_state


# =====================================================
# SIMULASI SETIAP ALGORITMA
# =====================================================

def run_simulation(algorithm_name, algorithm, initial_state=None):
    print("\n======================================")
    print("SIMULASI:", algorithm_name)
    print("======================================")

    npc = NPC()
    current_state = initial_state or "EXPLORE"

    for round_number in range(1, 6):
        if npc.hp <= 0:
            print("\nNPC telah kalah. Simulasi berhenti.")
            break

        print(f"\nRonde {round_number}")
        npc.show_status()

        if algorithm_name == "MARKOV SYSTEMS":
            action = algorithm(npc, current_state)
            current_state = action
        else:
            action = algorithm(npc)

        npc.update(action)

        print("Status setelah aksi:")
        npc.show_status()


# =====================================================
# PROGRAM UTAMA
# =====================================================

def main():
    random.seed(10)

    run_simulation(
        "DECISION TREE",
        decision_tree
    )

    run_simulation(
        "BEHAVIOUR TREE",
        behaviour_tree
    )

    run_simulation(
        "FUZZY LOGIC",
        fuzzy_logic
    )

    run_simulation(
        "MARKOV SYSTEMS",
        markov_systems
    )


if __name__ == "__main__":
    main()
