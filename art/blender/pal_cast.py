"""Extra palette entries for the sequel's cast (Penny, Old Dime, the crew, AUDIT, Gus's evolutions).
Imported by cast.py and gus2.py; never edits common.PALETTE's existing entries. Name prefixes pick the
in-game texture treatment (Fur_, Fabric_, Leather_, Plastic_, Enamel_, Glow_ ...), see Editor/Palette.cs.
`blender -b -P pal_cast.py` (or plain python) prints the entries as palette.json items."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from common import PALETTE
except ImportError:      # plain python: no bpy
    PALETTE = {}

# name: (hex, metallic, smoothness, emission)
CAST = {
    # fur
    'Fur_Taupe':    ('#A08C84', .0, .18, 0),   # Penny
    'Fur_Rust':     ('#CC6A2C', .0, .18, 0),   # Bolt
    'Fur_Ginger':   ('#E9A15A', .0, .18, 0),   # Bolt's lighter flank
    'Fur_Fawn':     ('#D7B48E', .0, .18, 0),   # Mops
    'Fur_Brown':    ('#6E4A34', .0, .18, 0),   # Quill
    'Fur_Smoke':    ('#B4AEB8', .0, .18, 0),   # Old Dime
    'Fur_White':    ('#F6F2EC', .0, .16, 0),   # Old Dime's face, badger stripe
    'Fur_Mouse':    ('#B9A397', .0, .18, 0),   # Pip & Squeak
    'Fur_Ink':      ('#25222C', .0, .26, 0),   # Velvet (glossier than Fur_Dark)
    'Skin_Tail':    ('#E8A4A2', .0, .40, 0),   # opossum / mouse tails and ears
    'Quill_Dark':   ('#3A2A24', .0, .40, 0),
    'Quill_Tip':    ('#F2E8D4', .0, .45, 0),
    'Iris_Blue':    ('#2E9ED8', .0, .85, 0),
    'Iris_Violet':  ('#8E5BD6', .0, .85, 0),
    'Iris_Brown':   ('#7A4A24', .0, .85, 0),
    # cloth (Fabric_ = knit normal map in game)
    'Fabric_Teal':  ('#1F8E92', .0, .14, 0),   # Penny's overalls
    'Fabric_TealDark': ('#125A62', .0, .14, 0),
    'Fabric_Mustard': ('#E9A928', .0, .12, 0),
    'Fabric_White': ('#EFE7D8', .0, .14, 0),   # shirts
    'Fabric_Denim': ('#3C5C8E', .0, .14, 0),   # Tater
    'Fabric_Oily':  ('#4A5466', .0, .16, 0),   # Bolt's overalls
    'Fabric_Navy':  ('#26325E', .0, .14, 0),
    'Fabric_Red':   ('#C02A30', .0, .14, 0),   # Velvet's waistcoat
    'Fabric_Blue':  ('#2C6CC0', .0, .14, 0),   # tube-runner uniforms
    'Fabric_Plum':  ('#5A2E66', .0, .14, 0),
    'Fabric_Tweed': ('#7A6046', .0, .10, 0),   # Old Dime's moth-eaten waistcoat
    'Fabric_Check': ('#5C4A3A', .0, .10, 0),   # his cap
    'Leather_Red':  ('#C23A2E', .0, .55, 0),   # Mops' racing jacket
    'Leather_Brown': ('#6A3D26', .0, .46, 0),
    # hard goods
    'Plastic_Green': ('#1E9E66', .0, .78, 0),  # visors
    'Plastic_Orange': ('#F07A1E', .0, .72, 0),
    'Enamel_Black': ('#1E1B25', .0, .84, 0),
    'Enamel_Blue':  ('#2160D0', .0, .78, 0),
    'Enamel_White': ('#F4F1EA', .0, .80, 0),
    'Enamel_Purple': ('#6B2D8C', .0, .76, 0),
    'Enamel_Green': ('#2C7A5A', .0, .78, 0),   # Quill's adding machine
    'Oil_Stain':    ('#191820', .0, .80, 0),
    'Gem_Amber':    ('#FFAE34', .1, .95, .35), # goggle lenses
    'Glow_Teal':    ('#38E8D8', .0, .5, 6),    # AUDIT's iris
    'Glow_Red':     ('#FF3B30', .0, .5, 6),
}
PALETTE.update(CAST)

if __name__ == '__main__':
    import json
    print(json.dumps([{'name': k, 'hex': v[0], 'metal': v[1], 'smooth': v[2], 'emit': v[3]} for k, v in CAST.items()], indent=1))
