import random
from Alphabet import Alphabet


class LanguageInterface:
    def __init__(self, alphabetInput):
        self.alphabet = Alphabet(alphabetInput)

        self._language = {
            x: ChunkedPool()
            for x in self.alphabet.getAlphaChr()
        }

        
    def dumpLanuage(self):
        print("Language pools:")
        for k, v in self._language.items():
            print(k, "->", v)


    @staticmethod
    def is_safe_char(ch: str) -> bool:
        code = ord(ch)

        if ch in {"<", ">", "&", '"', "'"}:
            return False

        if code < 32 or code == 127:
            return False

        if 0xD800 <= code <= 0xDFFF:
            return False
        
        if 0x0300 <= code <= 0x036F or 0x1AB0 <= code <= 0x1AFF:
            return False

        return True

    def getLanguage(self):
        return {
            ch: pool.to_list()
            for ch, pool in self._language.items()
        }

    def _safe_cmap_keys(self, cmap_dict: dict) -> list:
        safe_keys = []

        for key in cmap_dict.keys():
            if isinstance(key, str):
                if len(key) == 1 and self.is_safe_char(key):
                    safe_keys.append(key)
            elif isinstance(key, int):
                try:
                    ch = chr(key)
                except ValueError:
                    continue
                if self.is_safe_char(ch):
                    safe_keys.append(key)

        return safe_keys

    def weights_to_counts(
        self,
        weights: dict[str, float],
        safe_value_count: int,
        min_per_letter: int = 1
    ) -> dict[str, int]:
        letters = list(weights.keys())
        required = min_per_letter * len(letters)

        if safe_value_count < required:
            raise ValueError(
                f"Need at least {required} safe values to allocate {min_per_letter} per letter, "
                f"but only found {safe_value_count}."
            )

        counts = {ch: min_per_letter for ch in letters}
        remaining = safe_value_count - required

        if remaining == 0:
            return counts

        total_weight = sum(weights.values())
        if total_weight <= 0:
            raise ValueError("Total alphabet weight must be positive.")

        raw_counts = {
            ch: (weights[ch] / total_weight) * remaining
            for ch in letters
        }

        extra = {ch: int(raw_counts[ch]) for ch in letters}
        assigned = sum(extra.values())
        leftovers = remaining - assigned

        remainders = sorted(
            ((raw_counts[ch] - extra[ch], ch) for ch in letters),
            reverse=True
        )

        for _, ch in remainders[:leftovers]:
            extra[ch] += 1

        for ch in letters:
            counts[ch] += extra[ch]

        return counts

    def toLanguage(self, cmapDict=None, seed=-1, mode="font", pua_start=0xE000, pua_end=0xF8FF):
        rng = random.Random(seed) if seed != -1 else random.Random()

        # --- choose symbol source ---
        if mode == "font":
            if cmapDict is None:
                raise ValueError("cmapDict required for font mode")
            safe_input_list = self._safe_cmap_keys(cmapDict)
        elif mode == "pua":
            safe_input_list = [
                cp for cp in range(pua_start, pua_end + 1)
                if self.is_safe_char(chr(cp))
            ]

        else:
            raise ValueError(f"Unknown mode: {mode}")

        rng.shuffle(safe_input_list)

        # --- allocate pools ---
        weights = self.alphabet.alphabet
        counts = self.weights_to_counts(
            weights,
            safe_value_count=len(safe_input_list),
            min_per_letter=1
        )

        pos = 0
        for ch, count in counts.items():
            for _ in range(count):
                self._language[ch].append(safe_input_list[pos])
                pos += 1

    def __repr__(self):
        lines = ["LanguageInterface:"]

        for ch in sorted(self._language):
            pool = self._language[ch]
            lines.append(f"  {ch}: {pool}")

        return "\n".join(lines)

    def build_cmap_patch(self, original_cmap: dict[int, str]) -> dict[int, str]:
        patch = {}

        for plain_char, pool in self._language.items():
            plain_cp = ord(plain_char)

            if plain_cp not in original_cmap:
                raise KeyError(f"Character {repr(plain_char)} not found in original cmap")

            glyph_name = original_cmap[plain_cp]

            for encrypted_cp in pool.to_list():
                patch[encrypted_cp] = glyph_name

        return patch


class Chunk:
    __slots__ = ("data", "used", "next")

    def __init__(self, capacity=64):
        self.data = [0] * capacity
        self.used = 0
        self.next = None


class ChunkedPool:
    __slots__ = ("head", "tail", "length", "chunk_size")

    def __init__(self, chunk_size=64):
        self.head = None
        self.tail = None
        self.length = 0
        self.chunk_size = chunk_size

    def append(self, value):
        if self.tail is None:
            chunk = Chunk(self.chunk_size)
            self.head = self.tail = chunk
        elif self.tail.used == self.chunk_size:
            new_chunk = Chunk(self.chunk_size)
            self.tail.next = new_chunk
            self.tail = new_chunk

        self.tail.data[self.tail.used] = value
        self.tail.used += 1
        self.length += 1

    def extend(self, other):
        if other.head is None:
            return

        if self.head is None:
            self.head = other.head
            self.tail = other.tail
            self.length = other.length
        else:
            self.tail.next = other.head
            self.tail = other.tail
            self.length += other.length

    def to_list(self):
        out = []
        chunk = self.head
        while chunk:
            out.extend(chunk.data[:chunk.used])
            chunk = chunk.next
        return out

    def __repr__(self):
        chunks = 0
        node = self.head

        while node:
            chunks += 1
            node = node.next

        preview = []
        node = self.head

        while node and len(preview) < 10:
            preview.extend(node.data[:node.used])
            node = node.next

        if self.length > 10:
            preview.append("...")

        return f"ChunkedPool(len={self.length}, chunks={chunks}, preview={preview})"