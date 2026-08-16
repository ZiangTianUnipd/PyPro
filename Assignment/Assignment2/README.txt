Project Name: Pokemon Simulator Assignment 2

Name: Ziang Tian
Affiliation: Department of Information Engineering (DEI), Università degli Studi di Padova
Group Number: 9
Group Members: Ziang Tian, Zandong Tian, Xing Li

Project Overview:
This program extends the basic Pokemon battle simulator into an interactive
game engine. The player creates a trainer, chooses a starter Pokemon, explores
for wild Pokemon, visits the Pokemon Center and Store, and participates in
complete turn-based battles.

Key Implementations:
- PokemonCharacter and PokemonTrainer classes: Manage Pokemon statistics,
  moves, HP, PP, the trainer's team, active Pokemon, and items.
- Character creation: Allows the player to enter a trainer name and choose
  Bulbasaur, Charmander, or Squirtle as a starter.
- Story system: Provides commands to explore, restore the team at the Pokemon
  Center, refill items at the Pokemon Store, or exit the game.
- Battle system: Supports attacking, changing Pokemon, using Potions, throwing
  Poke Balls, and attempting to run away.
- State management: Enforces team-size limits, consumes PP and items, restores
  Pokemon, and handles victory, defeat, capture, and escape outcomes.

Requirements:
- Python 3
- No third-party packages are required. The program uses only Python's math
  and random standard-library modules.

How to Run:
1. Open a terminal in the Assignment2 folder.
2. Run:

   python assignment_2.py

3. Enter a trainer name and choose a starter using 0, 1, or 2.
4. Follow the commands displayed in the Story and Battle menus. Use x in the
   Story menu when you want to close the game.
