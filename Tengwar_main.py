from fontTools.ttLib import TTFont
from TengwarLanguageInterface import LanguageInterface
from TengwarHTMLParser import HTMLParser
from multiprocessing import Pool
from TextEncrypter import Encryptor
import time

def inject_font_css(html: str, font_filename: str = "modified.ttf", font_family: str = "MyCustomFont") -> str:
    css = f"""
        <style>
            @font-face {{
                font-family: '{font_family}';
                src: url('{font_filename}') format('truetype');
                font-weight: normal;
                font-style: normal;
            }}

            body, body * {{
                font-family: '{font_family}', sans-serif !important;
            }}
        </style>
    """

    if "</head>" in html:
        return html.replace("</head>", css + "\n</head>", 1)

    return "<head>" + css + "</head>\n" + html

def apply_patch_to_best_cmap(cmap: dict[int, str], patch: dict[int, str]) -> dict[int, str]:
    new_cmap = dict(cmap)
    new_cmap.update(patch)
    return new_cmap

def apply_patch_to_font_tables(font, patch: dict[int, str]) -> None:
    for table in font["cmap"].tables:
        if not table.isUnicode():
            continue

        for codepoint, glyph_name in patch.items():
            table.cmap[codepoint] = glyph_name

from fontTools.ttLib import TTFont

def main():
    font = TTFont(
        r"C:\Users\wdapp\Downloads\Tengwar\Inconsolata\Inconsolata-VariableFont_wdth,wght.ttf"
    )

    fileName = input("Enter the name of your file: ")

    parser = HTMLParser(fileName)
    spans = parser.get_encryptable_spans()

    cmap = font["cmap"].getBestCmap()

    # --- Alphabet extraction ---
    fileAlphabet = parser.get_encryptable_alphabet()

    # --- Filter by font support ---
    unsupported = {ch for ch in fileAlphabet if ord(ch) not in cmap}
    supported = fileAlphabet - unsupported

    if unsupported:
        print(f"Warning: unsupported plaintext characters will be left unchanged: {unsupported}")

    if not supported:
        print("No encryptable characters supported by this font.")
        return

    # --- Build language mapping (random from font or from the PUA) ---
    mode = input("Pool source? [font/pua]: ").strip().lower()
    if mode not in {"font", "pua"}:
        mode = "font"

    encoded = LanguageInterface(supported)

    if mode == "font":
        encoded.toLanguage(cmap, mode="font")
    else:
        encoded.toLanguage(mode="pua")

    # --- Patch font ---
    fontPatch = encoded.build_cmap_patch(cmap)

    stamp = int(time.time())
    font_filename = f"modified_{stamp}.ttf"
    font_family = f"MyCustomFont_{stamp}"

    apply_patch_to_font_tables(font, fontPatch)
    font.save(font_filename)
    print(f"Saved {font_filename}")

    # --- Encrypt HTML ---
    encryptor = Encryptor(encoded.getLanguage())

    new_strings = [
        encryptor.encryptHTMLString(span.text)
        for span in spans
    ]

    new_html = parser.rebuild_with_replacements(new_strings)

    # --- Inject font CSS ---
    new_html = inject_font_css(new_html, font_filename, font_family)

    print("dumping Language: ")
    encoded.dumpLanuage()

    # --- Save output ---
    output_name = f"output-{fileName}"
    with open(output_name, "w", encoding="utf-8") as f:
        f.write(new_html)

    print(f"Saved {output_name}")

while True:
    main()