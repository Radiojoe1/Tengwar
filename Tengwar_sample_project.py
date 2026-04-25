from fontTools.ttLib import TTFont


def main():
    # Load a font
    font = TTFont(r"C:\Users\wdapp\Downloads\Tengwar\Inconsolata\Inconsolata-VariableFont_wdth,wght.ttf")

    # List tables
    # print(font.keys())

    # Access cmap (character to glyph mapping)
    cmap = font['cmap']
    print(cmap)

    # Glyph names for 'a', 'e', and 'b'
    # Note: In most fonts, these are 'a', 'e', 'b'. 
    # Use font.getGlyphOrder() to confirm if necessary.
    target_glyphs = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p']
    source_glyph = 'b'

    b_gid = font.getGlyphOrder().index(source_glyph)

    # Update mapping for 'a' and 'e' to point to 'b's GID
    for table in cmap.tables:
        for target in target_glyphs:
            # Check if the character exists in the cmap
            if ord(target) in table.cmap:
                print(f"Remapping {target} (U+{ord(target):04X}) to {source_glyph}")
                table.cmap[ord(target)] = source_glyph

        # Save modified font
    font.save("modified.ttf")
    print(f"Saved file")



main()