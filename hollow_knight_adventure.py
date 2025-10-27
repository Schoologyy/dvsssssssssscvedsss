import random

# Area map
AREAS = {
    "Dirtmouth": ["Forgotten Crossroads"],
    "Forgotten Crossroads": ["Dirtmouth", "Greenpath", "Boss Room 1"],
    "Greenpath": ["Forgotten Crossroads", "Fungal Wastes", "Boss Room 2"],
    "Fungal Wastes": ["Greenpath", "City of Tears", "Boss Room 3"],
    "City of Tears": ["Fungal Wastes", "Ancient Basin", "Boss Room 4"],
    "Ancient Basin": ["City of Tears", "Final Boss Room"],
    "Boss Room 1": ["Forgotten Crossroads"],
    "Boss Room 2": ["Greenpath"],
    "Boss Room 3": ["Fungal Wastes"],
    "Boss Room 4": ["City of Tears"],
    "Final Boss Room": ["Ancient Basin"]
}

BOSSES = [
    {"name": "False Knight", "area": "Boss Room 1", "health": 40, "attack": 5},
    {"name": "Hornet", "area": "Boss Room 2", "health": 35, "attack": 7},
    {"name": "Dung Defender", "area": "Boss Room 3", "health": 45, "attack": 6},
    {"name": "Soul Master", "area": "Boss Room 4", "health": 60, "attack": 8},
    {"name": "Grimm", "area": "Final Boss Room", "health": 80, "attack": 10},
]

CHARMS = [
    {"name": "Quick Slash", "effect": "extra attack", "bonus": 3},
    {"name": "Long Nail", "effect": "range up", "bonus": 0},
    {"name": "Fragile Heart", "effect": "health up", "bonus": 10},
    {"name": "Shaman Stone", "effect": "magic up", "bonus": 2},
    {"name": "Steady Body", "effect": "no knockback", "bonus": 0},
]

NIL_UPGRADES = [
    {"name": "Empty Shell", "effect": "no effect"},
    {"name": "Cursed Mark", "effect": "max health -5"},
    {"name": "Odd Pebble", "effect": "no effect"},
]

ABILITIES = [
    {"name": "Heal", "effect": "restore health", "amount": 10, "uses": 5},
    {"name": "Double Strike", "effect": "double attack", "uses": 3},
]

class Knight:
    def __init__(self):
        self.max_health = 30
        self.health = 30
        self.charms = []
        self.upgrades = []
        self.abilities = {
            "Heal": ABILITIES[0]["uses"],
            "Double Strike": ABILITIES[1]["uses"]
        }
        self.current_area = "Dirtmouth"
        self.inventory = []
        self.bosses_defeated = set()
        self.visited_areas = set(["Dirtmouth"])

    def equip_charm(self, charm):
        self.charms.append(charm)
        if charm["effect"] == "health up":
            self.max_health += charm["bonus"]
            self.health = self.max_health

    def apply_upgrade(self, upgrade):
        self.upgrades.append(upgrade)
        if upgrade["effect"] == "max health -5":
            self.max_health -= 5
            self.health = max(self.health, self.max_health)

    def attack(self, double_strike=False):
        bonus = 0
        for charm in self.charms:
            if charm["effect"] == "extra attack":
                bonus += charm["bonus"]
        base_attack = 5 + bonus
        if double_strike:
            return base_attack * 2
        return base_attack

    def use_ability(self):
        print("\nAbilities:")
        for idx, ability in enumerate(ABILITIES):
            uses_left = self.abilities[ability["name"]]
            print(f"{idx+1}. {ability['name']} ({ability['effect']}) - Uses left: {uses_left}")
        print("0. Skip")
        choice = input("Choose an ability (number): ")
        if not choice.isdigit():
            print("Invalid input. Skipping ability.")
            return None
        choice = int(choice)
        if choice == 0:
            return None
        if 1 <= choice <= len(ABILITIES):
            ability = ABILITIES[choice-1]
            if self.abilities[ability["name"]] > 0:
                self.abilities[ability["name"]] -= 1
                return ability["name"]
            else:
                print("No uses left for this ability.")
        return None

def fight_boss(knight, boss):
    print(f"\nEncountered BOSS: {boss['name']} (HP: {boss['health']}) in {boss['area']}")
    boss_hp = boss["health"]
    while boss_hp > 0 and knight.health > 0:
        print(f"\nYour HP: {knight.health}/{knight.max_health} | Boss HP: {boss_hp}")
        ability_used = knight.use_ability()
        if ability_used == "Heal":
            heal_amt = ABILITIES[0]["amount"]
            knight.health = min(knight.max_health, knight.health + heal_amt)
            print(f"You heal for {heal_amt} HP. Your HP: {knight.health}")
            dmg = knight.attack()
        elif ability_used == "Double Strike":
            dmg = knight.attack(double_strike=True)
            print("You use Double Strike!")
        else:
            dmg = knight.attack()
        boss_hp -= dmg
        print(f"You hit {boss['name']} for {dmg} damage. Boss HP: {max(boss_hp,0)}")
        if boss_hp <= 0:
            print(f"You defeated {boss['name']}!")
            knight.bosses_defeated.add(boss['name'])
            return True
        knight.health -= boss["attack"]
        print(f"{boss['name']} hits you for {boss['attack']} damage. Your HP: {max(knight.health,0)}")
        if knight.health <= 0:
            print("You have been defeated!")
            return False
    return knight.health > 0

def explore(knight):
    while True:
        print(f"\nYou are in {knight.current_area}.")
        knight.visited_areas.add(knight.current_area)
        # Random events (treasure, nil upgrade, charm, enemy, rest)
        if random.random() < 0.25:
            event = random.choice(["charm", "nil", "heal"])
            if event == "charm":
                new_charm = random.choice([c for c in CHARMS if c not in knight.charms])
                print(f"You found a charm: {new_charm['name']}.")
                knight.equip_charm(new_charm)
            elif event == "nil":
                nil = random.choice(NIL_UPGRADES)
                print(f"You found a nil upgrade: {nil['name']} ({nil['effect']}).")
                knight.apply_upgrade(nil)
            elif event == "heal":
                print("You find a rest bench. Healed 10 HP.")
                knight.health = min(knight.max_health, knight.health + 10)
        # Boss encounter if in boss room and not yet defeated
        for boss in BOSSES:
            if knight.current_area == boss['area'] and boss['name'] not in knight.bosses_defeated:
                if not fight_boss(knight, boss):
                    print("Game over!")
                    return False
        # Victory
        if knight.current_area == "Final Boss Room" and "Grimm" in knight.bosses_defeated:
            print("Congratulations! You defeated all bosses!")
            return True
        # Show moves
        exits = AREAS[knight.current_area]
        print("Exits:")
        for idx, area in enumerate(exits):
            print(f"{idx+1}. {area}")
        choice = input("Where do you want to go? (number, or Q to quit): ").strip()
        if choice.lower() == "q":
            print("Game quit.")
            return False
        if not choice.isdigit():
            print("Invalid input.")
            continue
        choice = int(choice)
        if 1 <= choice <= len(exits):
            knight.current_area = exits[choice-1]
        else:
            print("Invalid exit.")

def play_game():
    knight = Knight()
    print("Welcome, Knight!")
    print("You begin your journey in Dirtmouth. Explore, find charms, and defeat all bosses!")
    # Equip a random charm and nil upgrade at start
    charm = random.choice(CHARMS)
    knight.equip_charm(charm)
    print(f"You equipped starting charm: {charm['name']} ({charm['effect']})")
    upgrade = random.choice(NIL_UPGRADES)
    knight.apply_upgrade(upgrade)
    print(f"You received upgrade: {upgrade['name']} ({upgrade['effect']})")
    # Start exploring
    explore(knight)

if __name__ == "__main__":
    play_game()