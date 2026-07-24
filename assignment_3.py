"""Assignment 3: random battles and Pokemon difficulty analysis."""
"""Student Names: Ziang Tian, Zandong Tian, Xing Li"""

import json
import math
import pickle
import random
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


STARTERS = ["bulbasaur", "charmander", "squirtle"]
NGAMES = 500
NBATTLES = 150
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs" / "assignment_3"


def read_json_lines(path):
    records = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
    return records


def load_game_data(data_dir=DATA_DIR):
    data_dir = Path(data_dir)
    pokemon_records = read_json_lines(data_dir / "pokemons.json")
    move_records = read_json_lines(data_dir / "moves.json")
    effectiveness_records = read_json_lines(data_dir / "type_effectiveness.json")

    pokemons = {}
    for pokemon in pokemon_records:
        pokemon["level"] = 1
        pokemon["moves"] = []
        pokemons[pokemon["name"]] = pokemon

    moves = {}
    for move in move_records:
        if move["power"] is None:
            continue
        moves[move["name"]] = {
            "name": move["name"],
            "type": move["type"],
            "category": move["category"],
            "power": move["power"],
            "accuracy": 1.0 if move["accuracy"] is None else move["accuracy"],
        }

    effectiveness = {}
    for relation in effectiveness_records:
        key = (relation["attack"], relation["defend"])
        effectiveness[key] = relation["effectiveness"]

    return {
        "pokemons": pokemons,
        "moves": moves,
        "effectiveness": effectiveness,
    }


def assign_random_moves(data):
    """Assign two legal random moves to every Pokemon."""

    for pokemon in data["pokemons"].values():
        selected = []

        # When possible, select one random move for each Pokemon type.
        for pokemon_type in pokemon["types"]:
            candidates = [
                move["name"]
                for move in data["moves"].values()
                if move["type"] == pokemon_type and move["name"] not in selected
            ]
            if candidates:
                selected.append(random.choice(candidates))
            if len(selected) == 2:
                break

        legal_moves = [
            move["name"]
            for move in data["moves"].values()
            if (move["type"] == "normal" or move["type"] in pokemon["types"])
            and move["name"] not in selected
        ]
        if len(selected) + len(legal_moves) < 2:
            raise ValueError(f"Not enough legal moves for {pokemon['name']}")

        if len(selected) < 2:
            selected.extend(random.sample(legal_moves, 2 - len(selected)))
        pokemon["moves"] = selected


def type_effect(move_type, defender_types, effectiveness):
    effect = 1
    for defender_type in defender_types:
        effect *= effectiveness.get((move_type, defender_type), 1)
    return effect


class PokemonCharacter:
    def __init__(self, pokemon_data, moves):
        self.name = pokemon_data["name"]
        self.level = pokemon_data["level"]
        self.types = pokemon_data["types"]
        self.baseStats = pokemon_data["baseStats"]
        self.moves = [moves[name] for name in pokemon_data["moves"]]
        self.current_hp = self.baseStats["hp"]

    def useMove(self, move, opponent, effectiveness):
        if random.random() >= move["accuracy"]:
            return 0

        if move["category"] == "physical":
            attack = self.baseStats["attack"]
            defense = opponent.baseStats["defense"]
        else:
            attack = self.baseStats["special"]
            defense = opponent.baseStats["special"]

        stability = 1.5 if move["type"] in self.types else 1
        effect = type_effect(move["type"], opponent.types, effectiveness)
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
        return damage


def simulate_battle(player_data, enemy_data, data):
    player = PokemonCharacter(player_data, data["moves"])
    enemy = PokemonCharacter(enemy_data, data["moves"])
    turns = 0

    while player.current_hp > 0 and enemy.current_hp > 0:
        turns += 1
        player.useMove(random.choice(player.moves), enemy, data["effectiveness"])
        if enemy.current_hp <= 0:
            break
        enemy.useMove(random.choice(enemy.moves), player, data["effectiveness"])

    return {
        "enemy": enemy.name,
        "result": "win" if enemy.current_hp <= 0 else "loss",
        "turns": turns,
        "residual_hp_percent": 100 * player.current_hp / player.baseStats["hp"],
    }


def run_random_battle_mode(data, games, battles):
    assign_random_moves(data)
    records = []
    enemies = list(data["pokemons"].values())

    for starter_name in STARTERS:
        starter = data["pokemons"][starter_name]
        for game in range(1, games + 1):
            for battle in range(1, battles + 1):
                enemy = random.choice(enemies)
                result = simulate_battle(starter, enemy, data)
                records.append(
                    {
                        "starter": starter_name,
                        "game": game,
                        "battle": battle,
                        **result,
                    }
                )

    return records


def save_statistics(records, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "battle_statistics.pickle").open("wb") as file:
        pickle.dump(records, file)


def plot_cumulative_victories(records, output_dir):
    fig, ax = plt.subplots(figsize=(8, 5))

    for starter in STARTERS:
        starter_records = [record for record in records if record["starter"] == starter]
        games = sorted({record["game"] for record in starter_records})
        curves = []
        for game in games:
            wins = [
                int(record["result"] == "win")
                for record in starter_records
                if record["game"] == game
            ]
            curves.append(np.cumsum(wins))
        average_curve = np.mean(curves, axis=0)
        ax.plot(
            range(1, len(average_curve) + 1),
            average_curve,
            label=starter.title(),
        )

    ax.set_title("Average cumulative victories")
    ax.set_xlabel("Battle")
    ax.set_ylabel("Victories")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "cumulative_victories.png", dpi=160)
    plt.close(fig)


def plot_enemy_difficulty(records, output_dir):
    analysis = {}

    for starter in STARTERS:
        starter_records = [record for record in records if record["starter"] == starter]
        grouped = defaultdict(list)
        for record in starter_records:
            grouped[record["enemy"]].append(record)

        enemies = sorted(grouped)
        win_rates = np.array(
            [
                100
                * np.mean(
                    [record["result"] == "win" for record in grouped[enemy]]
                )
                for enemy in enemies
            ]
        )
        residual_means = np.array(
            [
                np.mean(
                    [record["residual_hp_percent"] for record in grouped[enemy]]
                )
                for enemy in enemies
            ]
        )
        residual_stds = np.array(
            [
                np.std(
                    [record["residual_hp_percent"] for record in grouped[enemy]]
                )
                for enemy in enemies
            ]
        )
        mean_turns = np.array(
            [
                np.mean([record["turns"] for record in grouped[enemy]])
                for enemy in enemies
            ]
        )
        median_turns = np.median(
            [record["turns"] for record in starter_records]
        )

        novice = (win_rates >= 70) & (win_rates <= 90) & (residual_means > 50)
        skilled = (
            (win_rates >= 50)
            & (win_rates <= 70)
            & (mean_turns > median_turns)
        )
        analysis[starter] = {
            "novice": [enemies[index] for index in np.where(novice)[0]],
            "skilled": [enemies[index] for index in np.where(skilled)[0]],
        }

        x = np.arange(len(enemies))
        width = 0.38
        fig, ax = plt.subplots(figsize=(32, 9))
        ax.bar(
            x - width / 2,
            win_rates,
            width,
            label="Victories (%)",
            color="tab:blue",
        )
        ax.bar(
            x + width / 2,
            residual_means,
            width,
            yerr=residual_stds,
            label="Residual HP mean +/- std (%)",
            color="tab:orange",
        )
        if novice.any():
            ax.scatter(
                x[novice],
                np.minimum(win_rates[novice] + 5, 108),
                marker="*",
                s=90,
                color="green",
                label="Novice opponent",
                zorder=3,
            )
        if skilled.any():
            ax.scatter(
                x[skilled],
                np.minimum(win_rates[skilled] + 5, 108),
                marker="D",
                s=35,
                color="purple",
                label="Skilled opponent",
                zorder=3,
            )
        ax.set_title(f"Enemy difficulty for {starter.title()}")
        ax.set_ylabel("Percent")
        ax.set_ylim(0, 115)
        ax.set_xticks(x, [enemy.title() for enemy in enemies], rotation=90)
        ax.grid(axis="y", alpha=0.2)
        ax.legend()
        fig.tight_layout()
        fig.savefig(output_dir / f"enemy_difficulty_{starter}.png", dpi=160)
        plt.close(fig)

    return analysis


def run_experiment(games, battles, data_dir=DATA_DIR, output_dir=OUTPUT_DIR):
    data = load_game_data(data_dir)
    records = run_random_battle_mode(data, games, battles)
    output_dir = Path(output_dir)
    save_statistics(records, output_dir)
    plot_cumulative_victories(records, output_dir)
    analysis = plot_enemy_difficulty(records, output_dir)
    return records, analysis


def main():
    records, analysis = run_experiment(NGAMES, NBATTLES)
    print(f"Saved {len(records)} battle records to {OUTPUT_DIR}")
    for starter in STARTERS:
        print(f"\n{starter.title()}")
        print(f"Novice opponents: {analysis[starter]['novice']}")
        print(f"Skilled opponents: {analysis[starter]['skilled']}")


if __name__ == "__main__":
    main()
