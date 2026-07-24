"""Assignment 5: machine-learning Pokemon recommender system."""
"""Student Names: Ziang Tian, Zandong Tian, Xing Li"""

import json
import math
import random
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


NGAMES = 1000
NBATTLES = 500
RANDOM_STATE = 41
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs" / "assignment_5"

NUMERIC_FEATURES = [
    "player_hp",
    "player_attack",
    "player_defense",
    "player_speed",
    "player_special",
    "enemy_hp",
    "enemy_attack",
    "enemy_defense",
    "enemy_speed",
    "enemy_special",
]
CATEGORICAL_FEATURES = [
    "player_type_1",
    "player_type_2",
    "enemy_type_1",
    "enemy_type_2",
]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def read_json_lines(path):
    records = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
    return records


def load_data(data_dir=DATA_DIR):
    data_dir = Path(data_dir)

    pokemons = read_json_lines(data_dir / "pokemons.json")
    for pokemon in pokemons:
        pokemon["moves"] = []

    moves = {}
    for move in read_json_lines(data_dir / "moves.json"):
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
    for relation in read_json_lines(data_dir / "type_effectiveness.json"):
        effectiveness[(relation["attack"], relation["defend"])] = relation[
            "effectiveness"
        ]

    return pokemons, moves, effectiveness


def assign_random_moves(pokemons, moves):
    for pokemon in pokemons:
        selected = []

        for pokemon_type in pokemon["types"]:
            candidates = [
                move["name"]
                for move in moves.values()
                if move["type"] == pokemon_type and move["name"] not in selected
            ]
            if candidates:
                selected.append(random.choice(candidates))
            if len(selected) == 2:
                break

        legal_moves = [
            move["name"]
            for move in moves.values()
            if (move["type"] == "normal" or move["type"] in pokemon["types"])
            and move["name"] not in selected
        ]
        if len(selected) + len(legal_moves) < 2:
            raise ValueError(f"Not enough legal moves for {pokemon['name']}")
        if len(selected) < 2:
            selected.extend(random.sample(legal_moves, 2 - len(selected)))
        pokemon["moves"] = selected


def active_stats(base_stats, level):
    return {
        "hp": math.floor(base_stats["hp"] * 2 * level / 100) + level + 10,
        "attack": math.floor(base_stats["attack"] * 2 * level / 100) + 5,
        "defense": math.floor(base_stats["defense"] * 2 * level / 100) + 5,
        "speed": math.floor(base_stats["speed"] * 2 * level / 100) + 5,
        "special": math.floor(base_stats["special"] * 2 * level / 100) + 5,
    }


class PokemonCharacter:
    def __init__(self, pokemon_data, level, moves):
        self.name = pokemon_data["name"]
        self.level = level
        self.types = pokemon_data["types"]
        self.BaseStats = pokemon_data["baseStats"]
        self.ActStats = active_stats(self.BaseStats, level)
        self.moves = [moves[name] for name in pokemon_data["moves"]]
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


def simulate_battle(player, enemy, effectiveness):
    while player.current_hp > 0 and enemy.current_hp > 0:
        player.useMove(random.choice(player.moves), enemy, effectiveness)
        if enemy.current_hp <= 0:
            break
        enemy.useMove(random.choice(enemy.moves), player, effectiveness)
    return int(enemy.current_hp <= 0)


def type_columns(types):
    return types[0], types[1] if len(types) > 1 else "none"


def feature_row(player, enemy):
    player_type_1, player_type_2 = type_columns(player.types)
    enemy_type_1, enemy_type_2 = type_columns(enemy.types)
    return {
        **{f"player_{name}": player.ActStats[name] for name in player.ActStats},
        **{f"enemy_{name}": enemy.ActStats[name] for name in enemy.ActStats},
        "player_type_1": player_type_1,
        "player_type_2": player_type_2,
        "enemy_type_1": enemy_type_1,
        "enemy_type_2": enemy_type_2,
    }


def collect_dataset(games, battles, pokemons, moves, effectiveness):
    assign_random_moves(pokemons, moves)
    records = []

    for game in range(1, games + 1):
        player_data = random.choice(pokemons)
        player_level = random.randint(1, 20)

        for battle in range(1, battles + 1):
            enemy_data = random.choice(pokemons)
            enemy_level = random.randint(1, 20)
            player = PokemonCharacter(player_data, player_level, moves)
            enemy = PokemonCharacter(enemy_data, enemy_level, moves)
            won = simulate_battle(player, enemy, effectiveness)
            records.append(
                {
                    "game": game,
                    "battle": battle,
                    "player_name": player.name,
                    "enemy_name": enemy.name,
                    **feature_row(player, enemy),
                    "win": won,
                }
            )

    return pd.DataFrame(records)


def build_model():
    preprocessing = ColumnTransformer(
        [
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            (
                "types",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES,
            ),
        ]
    )
    classifier = LogisticRegression(max_iter=2000)
    return Pipeline(
        [("preprocessing", preprocessing), ("classifier", classifier)]
    )


def train_and_validate(dataset):
    train_df, test_df = train_test_split(
        dataset,
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=dataset["win"],
    )
    model = build_model()
    model.fit(train_df[FEATURES], train_df["win"])
    predictions = model.predict(test_df[FEATURES])
    probabilities = model.predict_proba(test_df[FEATURES])[:, 1]
    metrics = {
        "accuracy": accuracy_score(test_df["win"], predictions),
        "roc_auc": roc_auc_score(test_df["win"], probabilities),
    }
    validation = pd.DataFrame(
        {
            "win": test_df["win"],
            "predicted_win": predictions,
            "predicted_probability": probabilities,
        }
    )
    return model, metrics, validation


def plot_validation(validation, output_path):
    truth = validation["win"]
    prediction = validation["predicted_win"]
    probability = validation["predicted_probability"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))

    ConfusionMatrixDisplay(confusion_matrix(truth, prediction)).plot(
        ax=axes[0], colorbar=False
    )
    axes[0].set_title("Confusion matrix")

    false_positive, true_positive, _ = roc_curve(truth, probability)
    axes[1].plot(
        false_positive,
        true_positive,
        label=f"AUC = {roc_auc_score(truth, probability):.3f}",
    )
    axes[1].plot([0, 1], [0, 1], "--", color="gray")
    axes[1].set_title("ROC curve")
    axes[1].set_xlabel("False positive rate")
    axes[1].set_ylabel("True positive rate")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(output_path, dpi=160)
    plt.close(fig)


def recommend_pokemon(model, candidates, enemy):
    candidate_rows = pd.DataFrame(
        [feature_row(candidate, enemy) for candidate in candidates]
    )
    probabilities = model.predict_proba(candidate_rows[FEATURES])[:, 1]
    ranking = sorted(
        [
            {
                "pokemon": candidate.name,
                "win_probability": probability,
            }
            for candidate, probability in zip(candidates, probabilities)
        ],
        key=lambda result: result["win_probability"],
        reverse=True,
    )
    best = ranking[0]

    if best["win_probability"] <= 0.50:
        return {
            "action": "run_away",
            "best_probability": best["win_probability"],
            "ranking": ranking,
        }
    return {
        "action": "choose_pokemon",
        "recommended_pokemon": best["pokemon"],
        "best_probability": best["win_probability"],
        "ranking": ranking,
    }


def run_experiment(games, battles, data_dir=DATA_DIR, output_dir=OUTPUT_DIR):
    pokemons, moves, effectiveness = load_data(data_dir)
    dataset = collect_dataset(games, battles, pokemons, moves, effectiveness)
    model, metrics, validation = train_and_validate(dataset)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(output_dir / "training_dataset.csv", index=False)
    joblib.dump(model, output_dir / "pokemon_recommender.joblib")
    plot_validation(validation, output_dir / "model_validation.png")

    team_data = random.sample(pokemons, 6)
    team = [
        PokemonCharacter(pokemon, random.randint(1, 20), moves)
        for pokemon in team_data
    ]
    enemy = PokemonCharacter(random.choice(pokemons), random.randint(1, 20), moves)
    recommendation = recommend_pokemon(model, team, enemy)
    recommendation["enemy"] = enemy.name

    return dataset, metrics, recommendation


def main():
    dataset, metrics, recommendation = run_experiment(NGAMES, NBATTLES)
    print(f"Saved {len(dataset)} training samples to {OUTPUT_DIR}")
    print(f"Validation accuracy: {metrics['accuracy']:.3f}")
    print(f"Validation ROC-AUC: {metrics['roc_auc']:.3f}")
    print(f"Opponent: {recommendation['enemy']}")
    if recommendation["action"] == "run_away":
        print(
            "Recommendation: run away "
            f"(best probability {recommendation['best_probability']:.1%})."
        )
    else:
        print(
            "Recommendation: choose "
            f"{recommendation['recommended_pokemon']} "
            f"({recommendation['best_probability']:.1%})."
        )


if __name__ == "__main__":
    main()
