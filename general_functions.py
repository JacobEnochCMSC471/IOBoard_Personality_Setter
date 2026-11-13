import csv
from pathlib import Path


# Load in values from the personalities.csv file, combine into one dictionary.
def load_personalities(filepath: Path) -> dict:
    personalities = {}

    try:
        with open(filepath, "r", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                personalities[int(row["Personality_Num"])] = row["Personality_Name"]

        return personalities

    except FileNotFoundError as err:
        return {}