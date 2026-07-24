"""Integration tests for all five course assignments."""

from __future__ import annotations

import random
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import joblib

import assignment_1 as a1
import assignment_2 as a2
import assignment_3 as a3
import assignment_4 as a4
import assignment_5 as a5


class Assignment1Tests(unittest.TestCase):
    def test_combat_and_pp(self) -> None:
        move = {
            "name": "ember",
            "type": "fire",
            "category": "special",
            "power": 40,
            "accuracy": 1.0,
            "pp": 2,
        }
        attacker = a1.PokemonCharacter(
            "Charmander",
            ["fire"],
            {"hp": 39, "attack": 52, "defense": 43, "speed": 65, "special": 50},
            [move],
        )
        defender = a1.PokemonCharacter(
            "Bulbasaur",
            ["grass", "poison"],
            {"hp": 45, "attack": 49, "defense": 49, "speed": 45, "special": 65},
            [],
        )
        with mock.patch.object(a1.random, "random", side_effect=[0.0, 1.0, 0.0]):
            attacker.useMove(move, defender)
        self.assertEqual(move["pp"], 1)
        self.assertLess(defender.current_hp, defender.baseStats["hp"])

    def test_missed_move_still_uses_pp(self) -> None:
        move = {
            "name": "tackle",
            "type": "normal",
            "category": "physical",
            "power": 35,
            "accuracy": 0.0,
            "pp": 1,
        }
        stats = {"hp": 40, "attack": 45, "defense": 40, "speed": 56, "special": 35}
        attacker = a1.PokemonCharacter("Attacker", ["normal"], stats, [move])
        defender = a1.PokemonCharacter("Defender", ["normal"], stats, [])
        attacker.useMove(move, defender)
        self.assertEqual(move["pp"], 0)
        self.assertEqual(defender.current_hp, defender.baseStats["hp"])

    def test_trainer_limit(self) -> None:
        trainer = a1.PokemonTrainer("Test")
        pokemon = a1.PokemonCharacter(
            "Pokemon",
            ["normal"],
            {"hp": 40, "attack": 40, "defense": 40, "speed": 40, "special": 40},
            [],
        )
        for _ in range(6):
            trainer.add_pokemon(pokemon)
        with self.assertRaises(ValueError):
            trainer.add_pokemon(pokemon)


class Assignment2Tests(unittest.TestCase):
    def test_items_capture_and_restore(self) -> None:
        trainer = a2.PokemonTrainer("Test", a2.create_pokemon("bulbasaur"))
        story = a2.Story(trainer)
        battle = a2.Battle(trainer, a2.create_pokemon("caterpie"))
        trainer.active_pokemon.current_hp -= 25
        self.assertTrue(battle.use_potion())
        self.assertEqual(trainer.active_pokemon.current_hp, 40)
        self.assertEqual(trainer.items["potion"], 9)

        battle.opponent.current_hp = 1
        battle.opponent.moves[0]["pp"] -= 1
        with mock.patch.object(a2.random, "random", return_value=0.0):
            self.assertTrue(battle.throw_pokeball())
        self.assertIs(trainer.pokemon_list[-1], battle.opponent)
        self.assertEqual(trainer.pokemon_list[-1].current_hp, 1)
        self.assertEqual(
            trainer.pokemon_list[-1].moves[0]["pp"],
            trainer.pokemon_list[-1].moves[0]["max_pp"] - 1,
        )

        trainer.items = {"potion": 0, "pokeball": 0}
        story.pokemon_store()
        self.assertEqual(trainer.items, {"potion": 10, "pokeball": 10})
        trainer.active_pokemon.current_hp = 1
        trainer.active_pokemon.moves[0]["pp"] = 0
        story.pokemon_center()
        self.assertEqual(
            trainer.active_pokemon.current_hp,
            trainer.active_pokemon.baseStats["hp"],
        )
        self.assertEqual(
            trainer.active_pokemon.moves[0]["pp"],
            trainer.active_pokemon.moves[0]["max_pp"],
        )

    def test_run_away_probability(self) -> None:
        trainer = a2.PokemonTrainer("Test", a2.create_pokemon("squirtle"))
        battle = a2.Battle(trainer, a2.create_pokemon("pidgey"))
        with mock.patch.object(a2.random, "random", return_value=0.59):
            self.assertTrue(battle.run_away())
        with mock.patch.object(a2.random, "random", return_value=0.60):
            self.assertFalse(battle.run_away())

    def test_change_pokemon_and_enemy_random_attack(self) -> None:
        trainer = a2.PokemonTrainer("Test", a2.create_pokemon("bulbasaur"))
        trainer.add_pokemon(a2.create_pokemon("charmander"))
        battle = a2.Battle(trainer, a2.create_pokemon("pidgey"))
        with mock.patch("builtins.input", return_value="1"):
            self.assertTrue(battle.change_pokemon())
        self.assertEqual(trainer.active_pokemon.name, "Charmander")

        old_hp = trainer.active_pokemon.current_hp
        with mock.patch.object(a2.random, "choice", side_effect=lambda values: values[0]), mock.patch.object(
            a2.random, "random", side_effect=[0.0, 1.0, 0.0]
        ):
            battle.enemy_attack()
        self.assertLess(trainer.active_pokemon.current_hp, old_hp)

    def test_main_starts_story_immediately(self) -> None:
        trainer = mock.Mock()
        with mock.patch.object(a2, "create_character", return_value=trainer), mock.patch.object(
            a2, "Story"
        ) as story_class:
            a2.main()
        story_class.assert_called_once_with(trainer)
        story_class.return_value.play.assert_called_once_with()


class Assignment3Tests(unittest.TestCase):
    def test_effectiveness_stacks(self) -> None:
        data = a3.load_game_data("data")
        self.assertEqual(
            a3.type_effect(
                "electric", ["water", "flying"], data["effectiveness"]
            ),
            4.0,
        )
        random.seed(1)
        a3.assign_random_moves(data)
        self.assertTrue(
            all(
                len(pokemon["moves"]) == 2
                for pokemon in data["pokemons"].values()
            )
        )
        self.assertTrue(
            all(
                data["moves"][move_name]["type"] == "normal"
                or data["moves"][move_name]["type"] in pokemon["types"]
                for pokemon in data["pokemons"].values()
                for move_name in pokemon["moves"]
            )
        )

    def test_experiment_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            random.seed(5)
            records, analysis = a3.run_experiment(2, 3, "data", directory)
            self.assertEqual(len(records), 18)
            self.assertEqual(set(analysis), set(a3.STARTERS))
            expected = {
                "battle_statistics.pickle",
                "cumulative_victories.png",
                "enemy_difficulty_bulbasaur.png",
                "enemy_difficulty_charmander.png",
                "enemy_difficulty_squirtle.png",
            }
            self.assertEqual(expected, {path.name for path in Path(directory).iterdir()})


class Assignment4Tests(unittest.TestCase):
    def test_active_stats_formula(self) -> None:
        base = {"hp": 45, "attack": 49, "defense": 49, "speed": 45, "special": 65}
        stats = a4.active_stats(base, 20)
        self.assertEqual(stats["hp"], 48)
        self.assertEqual(stats["attack"], 24)

    def test_pandas_experiment_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            random.seed(4)
            battle_df, turn_df = a4.run_experiment(3, 3, "data", directory)
            self.assertEqual(len(battle_df), 9)
            self.assertFalse(turn_df.empty)
            self.assertTrue(battle_df["player_level"].between(1, 20).all())
            self.assertTrue(battle_df["enemy_level"].between(1, 20).all())
            expected = {
                "pokemons_dataframe.csv",
                "moves_dataframe.csv",
                "type_effectiveness_dataframe.csv",
                "battle_statistics.csv",
                "turn_statistics.csv",
                "hp_over_turns.png",
                "win_rate_level_type_heatmap.png",
            }
            self.assertEqual(expected, {path.name for path in Path(directory).iterdir()})


class Assignment5Tests(unittest.TestCase):
    def test_training_recommendation_and_saved_model(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            random.seed(8)
            dataset, metrics, recommendation = a5.run_experiment(
                10, 20, "data", directory
            )
            self.assertEqual(len(dataset), 200)
            self.assertGreaterEqual(metrics["roc_auc"], 0.5)
            self.assertIn(recommendation["action"], {"choose_pokemon", "run_away"})
            model_path = Path(directory) / "pokemon_recommender.joblib"
            model = joblib.load(model_path)
            self.assertTrue(hasattr(model, "predict_proba"))
            self.assertEqual(
                {
                    "training_dataset.csv",
                    "pokemon_recommender.joblib",
                    "model_validation.png",
                },
                {path.name for path in Path(directory).iterdir()},
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
