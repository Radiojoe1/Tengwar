from TengwarLanguageInterface import LanguageInterface
import random


class Encryptor:
    def __init__(self, inputLanguage: dict):
        self.key = inputLanguage

    def encryptHTMLString(self, inputStr: str) -> str:
        outStr = ""
        i = 0
        n = len(inputStr)

        while i < n:
            if inputStr[i] == "&":
                semi = inputStr.find(";", i + 1)
                if semi != -1:
                    outStr += inputStr[i:semi + 1]
                    i = semi + 1
                    continue

            if inputStr[i] in {"\n", "\r", "\t"}:
                outStr += inputStr[i]
            else:
                outStr += self.encryptChar(inputStr[i])

            i += 1

        return outStr

    def encryptChar(self, inputChar: str) -> str:
        if inputChar not in self.key:
            raise KeyError(f"No mapping for character: {repr(inputChar)}")

        value = random.choice(self.key[inputChar])

        if isinstance(value, int):
            return chr(value)

        if isinstance(value, str):
            return value

        raise TypeError(f"Unsupported mapped value type: {type(value).__name__}")