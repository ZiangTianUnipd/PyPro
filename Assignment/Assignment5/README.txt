Project Name: Pokemon Simulator Assignment 5

Name: Ziang Tian
Group Number: 9
Group Members: Ziang Tian, Zandong Tian, Xing Li

Project Overview:
This program generates Pokemon battle data and trains a machine-learning
recommender. The trained model estimates each team member's probability of
winning against an opponent and either recommends the best Pokemon or advises
the trainer to run away.

Key Implementations:
- Dataset generation: Simulates battles using Pokemon selected from the full
  included dataset and records numerical statistics and Pokemon types.
- Feature processing: Standardizes numerical features and one-hot encodes the
  player and enemy types.
- Model training: Trains and validates a Logistic Regression classifier using
  a reproducible train/test split.
- Model evaluation: Reports accuracy and ROC-AUC and creates a validation
  figure containing a confusion matrix and ROC curve.
- Pokemon recommender: Ranks a six-Pokemon team by predicted win probability
  and recommends running away when the best probability is not above 50%.
- Saved artifacts: Stores the training dataset, complete model pipeline, and
  validation figure for later use.

Included Files:
- assignment_5.py
- requirements.txt
- data/pokemons.json
- data/moves.json
- data/type_effectiveness.json

Requirements:
- Python 3
- joblib
- matplotlib
- pandas
- scikit-learn

How to Run:
1. Open a terminal in the Assignment5 folder.
2. Install the required packages:

   python -m pip install -r requirements.txt

3. Run:

   python assignment_5.py

4. The generated dataset, trained model, and validation figure will be saved
   in outputs/assignment_5.

Note:
The full program generates and processes 500,000 battle samples, so it may
take significant time and disk space to finish.
