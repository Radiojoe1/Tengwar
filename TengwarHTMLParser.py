from pathlib import Path
from collections import deque
from enum import Enum
from dataclasses import dataclass


class TagType(Enum):
    NONRENDERED = 1
    METADATA = 2
    INTERACTIVE = 3
    MEDIA = 4
    TEXTCONTAINER = 5


TAG_GROUPS = {
    "script": TagType.NONRENDERED,
    "style": TagType.NONRENDERED,
    "template": TagType.NONRENDERED,
    "head": TagType.METADATA,
    "title": TagType.METADATA,
    "meta": TagType.METADATA,
    "link": TagType.METADATA,
    "base": TagType.METADATA,
    "a": TagType.INTERACTIVE,
    "button": TagType.INTERACTIVE,
    "input": TagType.INTERACTIVE,
    "label": TagType.INTERACTIVE,
    "summary": TagType.INTERACTIVE,
    "details": TagType.INTERACTIVE,
    "form": TagType.INTERACTIVE,
    "img": TagType.MEDIA,
    "video": TagType.MEDIA,
    "audio": TagType.MEDIA,
    "source": TagType.MEDIA,
    "figure": TagType.TEXTCONTAINER,
    "figcaption": TagType.TEXTCONTAINER,
    "p": TagType.TEXTCONTAINER,
    "span": TagType.TEXTCONTAINER,
    "div": TagType.TEXTCONTAINER,
    "li": TagType.TEXTCONTAINER,
    "td": TagType.TEXTCONTAINER,
    "th": TagType.TEXTCONTAINER,
    "h1": TagType.TEXTCONTAINER,
    "h2": TagType.TEXTCONTAINER,
    "h3": TagType.TEXTCONTAINER,
    "h4": TagType.TEXTCONTAINER,
    "h5": TagType.TEXTCONTAINER,
    "h6": TagType.TEXTCONTAINER,
    "strong": TagType.TEXTCONTAINER,
    "em": TagType.TEXTCONTAINER,
    "b": TagType.TEXTCONTAINER,
    "i": TagType.TEXTCONTAINER,
    "small": TagType.TEXTCONTAINER,
    "mark": TagType.TEXTCONTAINER,
    "blockquote": TagType.TEXTCONTAINER,
    "caption": TagType.TEXTCONTAINER,
}

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img",
    "input", "link", "meta", "param", "source", "track", "wbr"
}


@dataclass
class Tag:
    name: str
    isClosing: bool
    isSelfClosing: bool
    group: TagType | None


@dataclass
class TextSpan:
    start: int
    end: int
    text: str
    tag: Tag | None


class HTMLParser:
    def __init__(self, fileName: str):
        path = Path("./HTMLInput") / fileName
        with open(path, "r", encoding="utf-8") as file:
            self.inString = file.read()

        

        

    def ParseDocument(self) -> list[TextSpan]:
        s = self.inString
        t: deque[tuple[Tag, int]] = deque()
        docIdx = 0
        docSize = len(s)

        spans: list[TextSpan] = []
        htmlString = ""
        stringStartIdx = 0

        while docIdx < docSize:
            if s[docIdx] == "<":
                if htmlString:
                    spans.append(
                        TextSpan(
                            start=stringStartIdx,
                            end=docIdx,
                            text=htmlString,
                            tag=t[-1][0] if t else None
                        )
                    )
                    htmlString = ""

                tag_obj, end_idx = self.analyzeTag(docIdx)

                if tag_obj.isClosing:
                    if not t:
                        print(f"error: unexpected closing tag {tag_obj.name}")
                    elif tag_obj.name == t[-1][0].name:
                        t.pop()
                    else:
                        print(
                            f"error: malformed HTML, closing {tag_obj.name}, "
                            f"expected {t[-1][0].name}"
                        )
                elif not tag_obj.isSelfClosing:
                    t.append((tag_obj, docIdx))

                docIdx = end_idx
                stringStartIdx = docIdx
                continue

            if not htmlString:
                stringStartIdx = docIdx

            htmlString += s[docIdx]
            docIdx += 1

        if htmlString:
            spans.append(
                TextSpan(
                    start=stringStartIdx,
                    end=docIdx,
                    text=htmlString,
                    tag=t[-1][0] if t else None
                )
            )

        return spans

    def analyzeTag(self, openingIdx: int) -> tuple[Tag, int]:
        s = self.inString
        n = len(s)

        if openingIdx < 0 or openingIdx >= n or s[openingIdx] != "<":
            raise ValueError("openingIdx must point to '<'")

        i = openingIdx + 1

        while i < n and s[i].isspace():
            i += 1

        isClosing = False
        if i < n and s[i] == "/":
            isClosing = True
            i += 1
            while i < n and s[i].isspace():
                i += 1

        name = ""
        while i < n and (s[i].isalnum() or s[i] in ["-", ":"]):
            name += s[i]
            i += 1

        name = name.lower()

        isSelfClosing = False
        quote_char = None

        while i < n:
            ch = s[i]

            if quote_char is not None:
                if ch == quote_char:
                    quote_char = None
                i += 1
                continue

            if ch == '"' or ch == "'":
                quote_char = ch
                i += 1
                continue

            if ch == "/":
                j = i + 1
                while j < n and s[j].isspace():
                    j += 1
                if j < n and s[j] == ">":
                    isSelfClosing = True
                i += 1
                continue

            if ch == ">":
                break

            i += 1

        endIdx = i + 1 if i < n and s[i] == ">" else n
        isSelfClosing = isSelfClosing or name in VOID_TAGS
        group = TAG_GROUPS.get(name)

        tag = Tag(
            name=name,
            isClosing=isClosing,
            isSelfClosing=isSelfClosing,
            group=group
        )

        return tag, endIdx    
    

    def get_encryptable_spans(self) -> list[TextSpan]:
        spans = self.ParseDocument()
        result = []

        for span in spans:
            if not span.text.strip():
                continue

            if span.tag is None:
                continue

            if span.tag.group == TagType.TEXTCONTAINER or span.tag.group == TagType.INTERACTIVE:
                result.append(span)
        
        for span in spans:
            print(repr(span.text))

        return result

    def rebuild_with_replacements(self, new_strings: list[str]) -> str:
        spans = self.get_encryptable_spans()

        if len(new_strings) != len(spans):
            raise ValueError(
                f"Expected {len(spans)} replacement strings, got {len(new_strings)}"
            )

        s = self.inString
        result = []
        last_idx = 0

        for span, new_text in zip(spans, new_strings):
            result.append(s[last_idx:span.start])
            result.append(new_text)
            last_idx = span.end

        result.append(s[last_idx:])
        return "".join(result)
    
    def get_encryptable_alphabet(self) -> set[str]:
        alphabet = set()

        for span in self.get_encryptable_spans():
            text = span.text
            i = 0
            n = len(text)

            while i < n:
                if text[i] == "&":
                    semi = text.find(";", i + 1)
                    if semi != -1:
                        i = semi + 1
                        continue

                ch = text[i]
                if ch not in {"\n", "\r", "\t"}:
                    alphabet.add(ch)

                i += 1

        return alphabet