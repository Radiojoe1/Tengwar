import json
from pathlib import Path


class Alphabet:
    def __init__(self, input_source=None):
        self.alphabet = {}

        # Case 1: input is a filename (string)
        if isinstance(input_source, str):
            path = Path("./Alphabets") / input_source
            with open(path, "r", encoding="utf-8") as file:
                self.alphabet = json.load(file)

        # Case 2: input is a set (or any iterable of characters)
        elif input_source is not None:
            for ch in input_source:
                self.alphabet[ch] = 1

    def append(self, key, value):
        self.alphabet[key] = value

    def save(self, output_filename=None):
        path = Path("./Alphabets") / (output_filename or "alphabet.json")
        with open(path, "w", encoding="utf-8") as file:
            json.dump(self.alphabet, file, indent=4)

    def getAlphaChr(self):
        return self.alphabet.keys()

    def __repr__(self):
        return f"Alphabet({self.alphabet})"