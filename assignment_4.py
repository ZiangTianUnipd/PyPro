"""Assignment 4: Pandas-based random battles with Pokemon levels."""
"""Student Names: Ziang Tian, Zandong Tian, Xing Li"""

import json
import math
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


STARTERS = ["bulbasaur", "charmander", "squirtle"]
NGAMES = 1000
NBATTLES = 150
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs" / "assignment_4"


def read_json_lines(path):
    records = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
    return records


def load_dataframes(data_dir=DATA_DIR):
    data_dir = Path(data_dir)

    pokemon_rows = []
    for pokemon in read_json_lines(data_dir / "pokemons.json"):
        pokemon_rows.append(
            {
                "name": pokemon["name"],
                "types": pokemon["types"],
                "base_hp": pokemon["baseStats"]["hp"],
                "base_attack": pokemon["baseStats"]["attack"],
                "base_defense": pokemon["baseStats"]["defense"],
                "base_speed": pokemon["baseStats"]["speed"],
                "base_special": pokemon["baseStats"]["special"],
            }
        )

    move_rows = []
    for move in read_json_lines(data_dir / "moves.json"):
        if move["power"] is None:
            continue
        move_rows.append(
            {
                "name": move["name"],
                "type": move["type"],
                "category": move["category"],
                "power": move["power"],
                "accuracy": 1.0 if move["accuracy"] is None else move["accuracy"],
            }
        )

    effectiveness_rows = []
    for relation in read_json_lines(data_dir / "type_effectiveness.json"):
        effectiveness_rows.append(
            {
                "attack": relation["attack"],
                "defend": relation["defend"],
                "effectiveness": relation["effectiveness"],
            }
        )

    return (
        pd.DataFrame(pokemon_rows),
        pd.DataFrame(move_rows),
        pd.DataFrame(effectiveness_rows),
    )


def assign_random_moves(pokemon_df, move_df):
    pokemon_df = pokemon_df.copy()
    pokemon_df["moves"] = None

    for index, pokemon in pokemon_df.iterrows():
        selected = []

        for pokemon_type in pokemon["types"]:
            candidates = move_df[
                (move_df["type"] == pokemon_type)
                & (~move_df["name"].isin(selected))
            ]["name"].tolist()
            if candidates:
                selected.append(random.choice(candidates))
            if len(selected) == 2:
                break

        legal_moves = move_df[
            (
                (move_df["type"] == "normal")
                | (move_df["type"].isin(pokemon["types"]))
            )
            & (~move_df["name"].isin(selected))
        ]["name"].tolist()
        if len(selected) + len(legal_moves) < 2:
            raise ValueError(f"Not enough legal moves for {pokemon['name']}")
        if len(selected) < 2:
            selected.extend(random.sample(legal_moves, 2 - len(selected)))

        pokemon_df.at[index, "moves"] = selected

    return pokemon_df


def active_stats(base_stats, level):
    return {
        "hp": math.floor(base_stats["hp"] * 2 * level / 100) + level + 10,
        "attack": math.floor(base_stats["attack"] * 2 * level / 100) + 5,
        "defense": math.floor(base_stats["defense"] * 2 * level / 100) + 5,
        "speed": math.floor(base_stats["speed"] * 2 * level / 100) + 5,
        "special": math.floor(base_stats["special"] * 2 * level / 100) + 5,
    }


def effectiveness_lookup(effectiveness_df):
    return {
        (row.attack, row.defend): row.effectiveness
        for row in effectiveness_df.itertuples()
    }


class PokemonCharacter:
    def __init__(self, pokemon_row, level, move_lookup):
        self.name = pokemon_row["name"]
        self.level = level
        self.types = pokemon_row["types"]
        self.BaseStats = {
            "hp": pokemon_row["base_hp"],
            "attack": pokemon_row["base_attack"],
            "defense": pokemon_row["base_defense"],
            "speed": pokemon_row["base_speed"],
            "special": pokemon_row["base_special"],
        }
        self.ActStats = active_stats(self.BaseStats, level)
        self.moves = [move_lookup[name] for name in pokemon_row["moves"]]
        self.current_hp = self.ActStats["hp"]

    def useMove(self, move, opponent, effectiveness):
        if random.random() >= move["accuracy"]:
            return 0

        if move["category"] == "physical":
            attack = self.ActStats["attack"]
            defense = opponent.ActStats["defense"]
        else:
            attack = self.ActStats["special"]
            defense = opponent.ActStats["special"]

        stability = 1.5 if move["type"] in self.types else 1
        effect = 1
        for defender_type in opponent.types:
            effect *= effectiveness.get((move["type"], defender_type), 1)
        critical = 2 if random.random() < self.ActStats["speed"] / 512 else 1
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


def simulate_battle(player_row, player_level, enemy_row, enemy_level, move_lookup, effectiveness):
    player = PokemonCharacter(player_row, player_level, move_lookup)
    enemy = PokemonCharacter(enemy_row, enemy_level, move_lookup)
    turn_rows = []
    turn = 0

    while player.current_hp > 0 and enemy.current_hp > 0:
        turn += 1
        player_move = random.choice(player.moves)
        player_damage = player.useMove(player_move, enemy, effectiveness)

        enemy_move_name = "none"
        enemy_damage = 0
        if enemy.current_hp > 0:
            enemy_move = random.choice(enemy.moves)
            enemy_move_name = enemy_move["name"]
            enemy_damage = enemy.useMove(enemy_move, player, effectiveness)

        turn_rows.append(
            {
                "turn": turn,
                "player_hp": player.current_hp,
                "player_hp_percent": 100 * player.current_hp / player.ActStats["hp"],
                "player_move": player_move["name"],
                "player_damage": player_damage,
                "enemy_move": enemy_move_name,
                "enemy_damage": enemy_damage,
            }
        )

    battle_row = {
        "starter": player.name,
        "player_level": player.level,
        "enemy": enemy.name,
        "enemy_level": enemy.level,
        "enemy_types": enemy.types,
        "won": int(enemy.current_hp <= 0),
        "turns": turn,
        "residual_hp_percent": 100 * player.current_hp / player.ActStats["hp"],
    }
    return battle_row, turn_rows


def run_new_random_battle_mode(games, battles, pokemon_df, move_df, effectiveness_df):
    pokemon_df = assign_random_moves(pokemon_df, move_df)
    move_lookup = {
        row["name"]: row.to_dict() for _, row in move_df.iterrows()
    }
    effectiveness = effectiveness_lookup(effectiveness_df)
    starters = pokemon_df[pokemon_df["name"].isin(STARTERS)]

    battle_rows = []
    turn_rows = []

    for game in range(1, games + 1):
        player_row = starters.iloc[random.randrange(len(starters))]
        player_level = random.randint(1, 20)

        for battle in range(1, battles + 1):
            enemy_row = pokemon_df.iloc[random.randrange(len(pokemon_df))]
            enemy_level = random.randint(1, 20)
            battle_row, battle_turns = simulate_battle(
                player_row,
                player_level,
                enemy_row,
                enemy_level,
                move_lookup,
                effectiveness,
            )
            battle_row.update({"game": game, "battle": battle})
            battle_rows.append(battle_row)

            for turn_row in battle_turns:
                turn_row.update(
                    {
                        "game": game,
                        "battle": battle,
                        "starter": player_row["name"],
                        "player_level": player_level,
                        "enemy": enemy_row["name"],
                        "enemy_level": enemy_level,
                    }
                )
                turn_rows.append(turn_row)

    return pd.DataFrame(battle_rows), pd.DataFrame(turn_rows), pokemon_df


def save_dataframes(pokemon_df, move_df, effectiveness_df, battle_df, turn_df, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    pokemon_df.to_csv(output_dir / "pokemons_dataframe.csv", index=False)
    move_df.to_csv(output_dir / "moves_dataframe.csv", index=False)
    effectiveness_df.to_csv(
        output_dir / "type_effectiveness_dataframe.csv", index=False
    )
    battle_df.to_csv(output_dir / "battle_statistics.csv", index=False)
    turn_df.to_csv(output_dir / "turn_statistics.csv", index=False)


def plot_hp_over_turns(turn_df, output_dir):
    hp = turn_df.groupby("turn")["player_hp_percent"].agg(["mean", "std"]).fillna(0)
    turns = hp.index.to_numpy()
    mean = hp["mean"].to_numpy()
    std = hp["std"].to_numpy()

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(turns, mean, label="Mean HP", color="tab:blue")
    ax.fill_between(
        turns,
        np.clip(mean - std, 0, 100),
        np.clip(mean + std, 0, 100),
        alpha=0.25,
        label="+/- 1 standard deviation",
    )
    ax.set_title("Player HP reduction over battle turns")
    ax.set_xlabel("Turn")
    ax.set_ylabel("Player HP (%)")
    ax.set_ylim(0, 105)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "hp_over_turns.png", dpi=160)
    plt.close(fig)


def plot_win_rate_heatmap(battle_df, output_dir):
    expanded = battle_df.explode("enemy_types")
    starters = sorted(battle_df["starter"].unique())
    fig, axes = plt.subplots(len(starters), 1, figsize=(13, 4 * len(starters)), squeeze=False)

    for index, starter in enumerate(starters):
        pivot = expanded[expanded["starter"] == starter].pivot_table(
            index="enemy_types",
            columns="enemy_level",
            values="won",
            aggfunc="mean",
        )
        pivot = pivot.reindex(columns=range(1, 21))
        image = axes[index, 0].imshow(
            pivot.to_numpy(),
            aspect="auto",
            vmin=0,
            vmax=1,
            cmap="viridis",
        )
        axes[index, 0].set_title(f"{starter.title()} win rate")
        axes[index, 0].set_xlabel("Enemy level")
        axes[index, 0].set_ylabel("Enemy type")
        axes[index, 0].set_xticks(range(20), range(1, 21))
        axes[index, 0].set_yticks(range(len(pivot.index)), pivot.index)
        fig.colorbar(image, ax=axes[index, 0], label="Win rate")

    fig.tight_layout()
    fig.savefig(output_dir / "win_rate_level_type_heatmap.png", dpi=160)
    plt.close(fig)


def run_experiment(games, battles, data_dir=DATA_DIR, output_dir=OUTPUT_DIR):
    pokemon_df, move_df, effectiveness_df = load_dataframes(data_dir)
    battle_df, turn_df, pokemon_df = run_new_random_battle_mode(
        games, battles, pokemon_df, move_df, effectiveness_df
    )
    output_dir = Path(output_dir)
    save_dataframes(
        pokemon_df,
        move_df,
        effectiveness_df,
        battle_df,
        turn_df,
        output_dir,
    )
    plot_hp_over_turns(turn_df, output_dir)
    plot_win_rate_heatmap(battle_df, output_dir)
    return battle_df, turn_df


def main():
    battle_df, turn_df = run_experiment(NGAMES, NBATTLES)
    print(f"Saved {len(battle_df)} battles and {len(turn_df)} turn records to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
