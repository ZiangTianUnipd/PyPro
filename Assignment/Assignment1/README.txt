Project Name: Pokemon Simulator Assignment 1

Name: Ziang Tian
Affiliation: Department of Information Engineering (DEI), Università degli Studi di Padova
Group Number: 9
Group Members: Ziang Tian, Zandong Tian, Xing Li

Project Overview:
This program implements the first stage of a command-line Pokemon battle
simulator. The player enters a trainer name, chooses one of three starter
Pokemon, and battles an opponent until one Pokemon's HP reaches zero.

Key Implementations:
- PokemonCharacter class: Stores each Pokemon's name, level, types, base
  statistics, moves, and current HP. It also prevents a Pokemon from having
  more than four moves or duplicate moves.
- PokemonTrainer class: Stores the trainer's name, Pokemon team, and items.
  A trainer can carry no more than six Pokemon.
- Combat system: The useMove() method applies move accuracy, PP consumption,
  physical or special statistics, same-type attack bonus, critical hits,
  random luck, and the required damage formula.
- Resource and state management: HP changes throughout the battle, and every
  attempted move consumes one PP. A move cannot be used when its PP is zero.
- Battle loop: The program continues until either the player's Pokemon or the
  opponent reaches zero HP.

Requirements:
- Python 3
- No third-party packages are required. The program uses only Python's math
  and random standard-library modules.

How to Run:
1. Open a terminal in the Assignment1 folder.
2. Run:

   python assignment_1.py

3. Enter a trainer name, choose a starter using 0, 1, or 2, and select moves
   using the displayed move numbers.
