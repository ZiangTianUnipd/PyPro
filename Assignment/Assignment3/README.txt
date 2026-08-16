Project Name: Pokemon Simulator Assignment 3

Name: Ziang Tian
Affiliation: Department of Information Engineering (DEI), Università degli Studi di Padova
Group Number: 9
Group Members: Ziang Tian, Zandong Tian, Xing Li

Project Overview:
This program replaces the manually defined Pokemon data with JSON Lines data
files and runs automatic random battles. It applies type effectiveness, saves
battle statistics, and creates figures for cumulative victories and enemy
difficulty.

Key Implementations:
- Data loading: Reads Pokemon, moves, and type-effectiveness information from
  the included data folder.
- Move assignment: Gives every Pokemon two different legal moves based on its
  own types or the Normal type.
- Combat simulation: Applies move accuracy, physical or special statistics,
  same-type attack bonus, type effectiveness, critical hits, and random luck.
- Random Battle Mode: Simulates battles for Bulbasaur, Charmander, and
  Squirtle against randomly selected opponents.
- Analysis and output: Saves battle records in Pickle format and creates one
  cumulative-victory plot plus three enemy-difficulty plots.

Included Files:
- assignment_3.py
- requirements.txt
- data/pokemons.json
- data/moves.json
- data/type_effectiveness.json

Requirements:
- Python 3
- matplotlib
- numpy

How to Run:
1. Open a terminal in the Assignment3 folder.
2. Install the required packages:

   python -m pip install -r requirements.txt

3. Run:

   python assignment_3.py

4. The generated Pickle file and PNG figures will be saved in
   outputs/assignment_3.
