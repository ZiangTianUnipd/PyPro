"""Assignment 1: Pokemon classes and basic combat."""
"""Student Names: Ziang Tian, Zandong Tian, Xing Li"""

import math
import random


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

        # A move loses one PP even when it misses.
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


class PokemonTrainer:
    def __init__(self, name):
        self.name = name
        self.pokemon_list = []
        self.items = []

    def add_pokemon(self, pokemon):
        if len(self.pokemon_list) >= 6:
            raise ValueError("A trainer can carry at most six Pokemon.")
        self.pokemon_list.append(pokemon)


def main():
    moves = {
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
    }

    starters = [
        {
            "name": "Bulbasaur",
            "types": ["grass", "poison"],
            "baseStats": {
                "hp": 45,
                "attack": 49,
                "defense": 49,
                "speed": 45,
                "special": 65,
            },
            "moves": ["tackle", "razor leaf"],
        },
        {
            "name": "Charmander",
            "types": ["fire"],
            "baseStats": {
                "hp": 39,
                "attack": 52,
                "defense": 43,
                "speed": 65,
                "special": 50,
            },
            "moves": ["tackle", "ember"],
        },
        {
            "name": "Squirtle",
            "types": ["water"],
            "baseStats": {
                "hp": 44,
                "attack": 48,
                "defense": 65,
                "speed": 43,
                "special": 50,
            },
            "moves": ["tackle", "water gun"],
        },
    ]

    trainer = PokemonTrainer(input("Trainer name: ").strip() or "Ash")

    print("Options:")
    for index, pokemon in enumerate(starters):
        print(f"{index}: {pokemon['name']}")

    try:
        choice = int(input("Choose starter: "))
    except ValueError:
        choice = 0
    if choice not in range(len(starters)):
        choice = 0

    selected = starters[choice]
    player_pokemon = PokemonCharacter(
        selected["name"],
        selected["types"],
        selected["baseStats"],
        [moves[name].copy() for name in selected["moves"]],
    )
    trainer.add_pokemon(player_pokemon)

    # Use another Pokemon from the data provided in the slides as the opponent.
    opponent_data = starters[(choice + 1) % len(starters)]
    opponent = PokemonCharacter(
        opponent_data["name"],
        opponent_data["types"],
        opponent_data["baseStats"],
        [moves[name].copy() for name in opponent_data["moves"]],
    )

    while player_pokemon.current_hp > 0 and opponent.current_hp > 0:
        print(
            f"\n{player_pokemon.name}: {player_pokemon.current_hp} HP | "
            f"{opponent.name}: {opponent.current_hp} HP"
        )
        for index, move in enumerate(player_pokemon.moves):
            print(f"{index}: {move['name']} (PP: {move['pp']})")

        try:
            move_index = int(input("Choose move: "))
            selected_move = player_pokemon.moves[move_index]
            if move_index < 0:
                raise IndexError
        except (ValueError, IndexError):
            print("Invalid move.")
            continue

        if selected_move["pp"] <= 0:
            print(f"{selected_move['name']} has no PP left.")
            continue

        player_pokemon.useMove(selected_move, opponent)
        if opponent.current_hp <= 0:
            print(f"{opponent.name} fainted. You win!")
            break

        available_moves = [move for move in opponent.moves if move["pp"] > 0]
        if available_moves:
            opponent.useMove(available_moves[0], player_pokemon)
        if player_pokemon.current_hp <= 0:
            print(f"{player_pokemon.name} fainted. You lose.")


if __name__ == "__main__":
    main()
