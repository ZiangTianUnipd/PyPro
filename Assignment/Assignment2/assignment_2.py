"""Assignment 2: Pokemon game engine with Story and Battle."""
"""Student Names: Ziang Tian, Zandong Tian, Xing Li"""

import math
import random


MOVE_DATA = {
    "tackle": {
        "name": "tackle",
        "type": "normal",
        "category": "physical",
        "power": 35,
        "accuracy": 0.95,
        "pp": 35,
    },
    "razor leaf": {
        "name": "razor leaf",
        "type": "grass",
        "category": "physical",
        "power": 55,
        "accuracy": 0.95,
        "pp": 25,
    },
    "ember": {
        "name": "ember",
        "type": "fire",
        "category": "special",
        "power": 40,
        "accuracy": 1.0,
        "pp": 25,
    },
    "water gun": {
        "name": "water gun",
        "type": "water",
        "category": "special",
        "power": 40,
        "accuracy": 1.0,
        "pp": 25,
    },
    "peck": {
        "name": "peck",
        "type": "flying",
        "category": "physical",
        "power": 35,
        "accuracy": 1.0,
        "pp": 35,
    },
    "twineedle": {
        "name": "twineedle",
        "type": "bug",
        "category": "physical",
        "power": 25,
        "accuracy": 1.0,
        "pp": 20,
    },
}


POKEMON_DATA = {
    "bulbasaur": {
        "name": "Bulbasaur",
        "types": ["grass", "poison"],
        "baseStats": {"hp": 45, "attack": 49, "defense": 49, "speed": 45, "special": 65},
        "moves": ["tackle", "razor leaf"],
    },
    "charmander": {
        "name": "Charmander",
        "types": ["fire"],
        "baseStats": {"hp": 39, "attack": 52, "defense": 43, "speed": 65, "special": 50},
        "moves": ["tackle", "ember"],
    },
    "squirtle": {
        "name": "Squirtle",
        "types": ["water"],
        "baseStats": {"hp": 44, "attack": 48, "defense": 65, "speed": 43, "special": 50},
        "moves": ["tackle", "water gun"],
    },
    "caterpie": {
        "name": "Caterpie",
        "types": ["bug"],
        "baseStats": {"hp": 45, "attack": 30, "defense": 35, "speed": 45, "special": 20},
        "moves": ["twineedle"],
    },
    "pidgey": {
        "name": "Pidgey",
        "types": ["normal", "flying"],
        "baseStats": {"hp": 40, "attack": 45, "defense": 40, "speed": 56, "special": 35},
        "moves": ["tackle", "peck"],
    },
    "rattata": {
        "name": "Rattata",
        "types": ["normal"],
        "baseStats": {"hp": 30, "attack": 56, "defense": 35, "speed": 72, "special": 25},
        "moves": ["tackle"],
    },
}


STARTERS = ["bulbasaur", "charmander", "squirtle"]
WILD_POKEMON = ["caterpie", "pidgey", "rattata"]


class PokemonCharacter:
    def __init__(self, name, types, baseStats, moves):
        if len(moves) > 4:
            raise ValueError("A Pokemon can have at most four moves.")
        if len({move["name"] for move in moves}) != len(moves):
            raise ValueError("A Pokemon cannot have repeated moves.")

        self.name = name
        self.level = 1
        self.types = types
        self.baseStats = baseStats
        self.moves = moves
        self.current_hp = baseStats["hp"]

    def useMove(self, move, opponent):
        if move["pp"] <= 0:
            print(f"{self.name}'s {move['name']} has no PP left.")
            return

        move["pp"] -= 1
        if random.random() >= move["accuracy"]:
            print(f"{self.name}'s {move['name']} missed.")
            return

        if move["category"] == "physical":
            attack = self.baseStats["attack"]
            defense = opponent.baseStats["defense"]
        else:
            attack = self.baseStats["special"]
            defense = opponent.baseStats["special"]

        stability = 1.5 if move["type"] in self.types else 1
        effect = 1
        critical = 2 if random.random() < self.baseStats["speed"] / 512 else 1
        luck = 0.85 + 0.15 * random.random()
        modifier = stability * effect * critical * luck
        damage = math.floor(
            (
                ((2 * self.level + 10) / 250)
                * (attack / defense)
                * move["power"]
                + 2
            )
            * modifier
        )
        opponent.current_hp = max(0, opponent.current_hp - damage)
        print(f"{self.name} used {move['name']} for {damage} damage.")
        if critical == 2:
            print("Critical hit!")

    def restore(self):
        self.current_hp = self.baseStats["hp"]
        for move in self.moves:
            move["pp"] = move["max_pp"]


class PokemonTrainer:
    def __init__(self, name, starter):
        self.name = name
        self.pokemon_list = [starter]
        self.active_pokemon = starter
        self.items = {"potion": 10, "pokeball": 10}

    def add_pokemon(self, pokemon):
        if len(self.pokemon_list) >= 6:
            return False
        self.pokemon_list.append(pokemon)
        return True

    def all_pokemon_fainted(self):
        return all(pokemon.current_hp <= 0 for pokemon in self.pokemon_list)


def create_pokemon(pokemon_name):
    data = POKEMON_DATA[pokemon_name]
    moves = []
    for move_name in data["moves"]:
        move = MOVE_DATA[move_name].copy()
        move["max_pp"] = move["pp"]
        moves.append(move)
    return PokemonCharacter(data["name"], data["types"], data["baseStats"], moves)


class Battle:
    def __init__(self, trainer, opponent):
        self.trainer = trainer
        self.opponent = opponent

    def use_potion(self):
        pokemon = self.trainer.active_pokemon
        if self.trainer.items["potion"] <= 0:
            print("No Potions left.")
            return False
        if pokemon.current_hp >= pokemon.baseStats["hp"]:
            print(f"{pokemon.name} already has maximum HP.")
            return False

        old_hp = pokemon.current_hp
        pokemon.current_hp = min(pokemon.baseStats["hp"], pokemon.current_hp + 20)
        self.trainer.items["potion"] -= 1
        print(f"{pokemon.name} recovered {pokemon.current_hp - old_hp} HP.")
        return True

    def throw_pokeball(self):
        if self.trainer.items["pokeball"] <= 0:
            print("No Pokeballs left.")
            return None
        if len(self.trainer.pokemon_list) >= 6:
            print("The Pokemon list is full.")
            return None

        self.trainer.items["pokeball"] -= 1
        catch_probability = 1 - (
            self.opponent.current_hp / self.opponent.baseStats["hp"]
        )
        if random.random() < catch_probability:
            self.trainer.add_pokemon(self.opponent)
            print(f"You caught {self.opponent.name}!")
            return True

        print(f"{self.opponent.name} escaped from the Pokeball.")
        return False

    def run_away(self):
        if random.random() < 0.60:
            print("You ran away successfully.")
            return True
        print("You could not run away.")
        return False

    def change_pokemon(self):
        for index, pokemon in enumerate(self.trainer.pokemon_list):
            print(f"{index}: {pokemon.name} (HP: {pokemon.current_hp})")
        try:
            index = int(input("Choose Pokemon: "))
            pokemon = self.trainer.pokemon_list[index]
            if index < 0 or pokemon.current_hp <= 0:
                raise IndexError
        except (ValueError, IndexError):
            print("That Pokemon cannot be selected.")
            return False

        self.trainer.active_pokemon = pokemon
        return True

    def enemy_attack(self):
        available_moves = [move for move in self.opponent.moves if move["pp"] > 0]
        if available_moves:
            self.opponent.useMove(
                random.choice(available_moves), self.trainer.active_pokemon
            )

    def play(self):
        print(f"A wild {self.opponent.name} appeared!")

        while True:
            active = self.trainer.active_pokemon
            print(
                f"\n{active.name}: {active.current_hp} HP | "
                f"{self.opponent.name}: {self.opponent.current_hp} HP"
            )
            action = input("[a]ttack [c]hange [i]tem [r]un: ").strip().lower()

            if action == "a":
                for index, move in enumerate(active.moves):
                    print(f"{index}: {move['name']} (PP: {move['pp']})")
                try:
                    move_index = int(input("Choose move: "))
                    move = active.moves[move_index]
                    if move_index < 0 or move["pp"] <= 0:
                        raise IndexError
                except (ValueError, IndexError):
                    print("That move cannot be used.")
                    continue

                active.useMove(move, self.opponent)
                if self.opponent.current_hp <= 0:
                    print(f"{self.opponent.name} was defeated.")
                    return "win"

            elif action == "c":
                if not self.change_pokemon():
                    continue

            elif action == "i":
                item = input("[p]otion or Poke[b]all: ").strip().lower()
                if item == "p":
                    if not self.use_potion():
                        continue
                elif item == "b":
                    caught = self.throw_pokeball()
                    if caught is None:
                        continue
                    if caught:
                        return "caught"
                else:
                    print("Invalid item.")
                    continue

            elif action == "r":
                if self.run_away():
                    return "escaped"

            else:
                print("Invalid action.")
                continue

            self.enemy_attack()
            if self.trainer.all_pokemon_fainted():
                print("All your Pokemon were defeated.")
                return "lost"

            if self.trainer.active_pokemon.current_hp <= 0:
                print(f"{self.trainer.active_pokemon.name} was defeated.")
                while not self.change_pokemon():
                    pass


class Story:
    def __init__(self, trainer):
        self.trainer = trainer

    def pokemon_center(self):
        for pokemon in self.trainer.pokemon_list:
            pokemon.restore()
        print("All Pokemon were restored.")

    def pokemon_store(self):
        self.trainer.items = {"potion": 10, "pokeball": 10}
        print("Items were refilled to 10 Potions and 10 Pokeballs.")

    def explore(self):
        if random.random() >= 0.80:
            print("No wild Pokemon appeared.")
            return

        opponent = create_pokemon(random.choice(WILD_POKEMON))
        result = Battle(self.trainer, opponent).play()
        if result == "lost":
            print("Returning to the Pokemon Center.")
            self.pokemon_center()

    def play(self):
        while True:
            action = input(
                "\n[e]xplore Pokemon [c]enter Pokemon [s]tore e[x]it: "
            ).strip().lower()
            if action == "e":
                self.explore()
            elif action == "c":
                self.pokemon_center()
            elif action == "s":
                self.pokemon_store()
            elif action == "x":
                print("Game closed.")
                return
            else:
                print("Invalid action.")


def create_character():
    trainer_name = input("Trainer name: ").strip() or "Ash"
    print("Choose your starter Pokemon:")
    for index, name in enumerate(STARTERS):
        print(f"{index}: {POKEMON_DATA[name]['name']}")

    try:
        choice = int(input("Starter: "))
    except ValueError:
        choice = 0
    if choice not in range(len(STARTERS)):
        choice = 0

    return PokemonTrainer(trainer_name, create_pokemon(STARTERS[choice]))


def main():
    trainer = create_character()
    Story(trainer).play()


if __name__ == "__main__":
    main()
