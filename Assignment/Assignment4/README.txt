Project Name: Pokemon Simulator Assignment 4

Name: Ziang Tian
Group Number: 9
Group Members: Ziang Tian, Zandong Tian, Xing Li

Project Overview:
This program extends Random Battle Mode with Pandas data structures, Pokemon
levels, calculated active statistics, and detailed turn-by-turn records. It
saves the processed data and battle results as CSV files and creates two
analytical figures.

Key Implementations:
- Pandas data model: Converts Pokemon, moves, and type effectiveness from the
  included JSON Lines files into DataFrames.
- Level system: Assigns levels from 1 to 20 and calculates active HP, Attack,
  Defense, Speed, and Special statistics from the base statistics.
- Battle simulation: Uses level-dependent statistics, legal random moves, and
  type effectiveness in automatic battles.
- Detailed statistics: Records both one row per battle and one row per battle
  turn, including HP, selected moves, and damage.
- Analysis and output: Saves five CSV files and creates an HP-over-turns plot
  and a level/type win-rate heatmap.

Included Files:
- assignment_4.py
- requirements.txt
- data/pokemons.json
- data/moves.json
- data/type_effectiveness.json

Requirements:
- Python 3
- matplotlib
- numpy
- pandas

How to Run:
1. Open a terminal in the Assignment4 folder.
2. Install the required packages:

   python -m pip install -r requirements.txt

3. Run:

   python assignment_4.py

4. The generated CSV files and PNG figures will be saved in
   outputs/assignment_4.

Note:
The full program simulates 150,000 battles and records every turn, so it may
take some time and use additional disk space.
