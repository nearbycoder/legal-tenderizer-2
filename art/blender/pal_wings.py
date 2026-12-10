"""Palette additions for the five wings of Legal Tenderizer 2. Imported for its side effect: PALETTE.update(...).
Names reuse the prefixes Palette.cs keys its texture rules on (Stone_* gets the stone normal map, Fabric_*/Velvet_* knit,
Wood_* wood, anything metallic > .5 the metal map, Enamel_/Plastic_/Marble_ the glossy painted look, Glow_* emission).
Run directly to write game/Assets/Art/palette_wings.json in the same format as palette.json, ready to merge:
  blender -b --factory-startup -P art/blender/pal_wings.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import PALETTE, ROOT

# name: (hex, metallic, smoothness, emission)
WINGS = {
    # W1 Evidence Lockup: cold concrete, institutional teal paint, galvanised steel, police blue, patrol lights
    'Stone_Concrete':      ('#7E8A92', .0, .30, 0), 'Stone_ConcreteDark': ('#4A555E', .0, .28, 0), 'Stone_ConcreteDeep': ('#2E363D', .0, .26, 0), 'Stone_ConcreteWarm': ('#857A70', .0, .30, 0), 'Stone_ConcreteDock': ('#5E5850', .0, .34, 0), 'Stone_ConcreteDockB': ('#655E55', .0, .30, 0),
    'Enamel_Institution':  ('#5A948E', .0, .62, 0), 'Enamel_InstitutionDark': ('#1E4A50', .0, .60, 0), 'Enamel_PoliceBlue': ('#1A3566', .0, .66, 0),
    'Enamel_Locker':       ('#466274', .0, .58, 0), 'Enamel_Bone': ('#A9A28C', .0, .60, 0), 'Stone_Terrazzo': ('#4D585D', .0, .55, 0), 'Enamel_Freezer': ('#AEBBC2', .0, .66, 0), 'Steel_Galv': ('#A7B1B7', 1., .52, 0), 'Steel_Wire': ('#C3CBD0', 1., .62, 0),
    'Plastic_Tape':        ('#F4CF1D', .0, .70, 0), 'Plastic_VCT': ('#8A9592', .0, .62, 0), 'Plastic_VCTDark': ('#55636A', .0, .60, 0),
    'Paper_Manila':        ('#E0C27E', .0, .22, 0), 'Glow_Fluoro': ('#E4F4FF', .0, .5, 6), 'Glow_PatrolRed': ('#FF2238', .0, .5, 7), 'Glow_PatrolBlue': ('#2C66FF', .0, .5, 7),
    # W2 Armored Depot: warehouse steel, hazard yellow, depot blue, armoured-truck green, sodium light
    'Enamel_Safety':       ('#F2B60E', .0, .64, 0), 'Enamel_SafetyDark': ('#A8780A', .0, .60, 0), 'Enamel_DepotBlue': ('#24476A', .0, .62, 0), 'Enamel_RackOrange': ('#E0611C', .0, .66, 0),
    'Enamel_Armor':        ('#33503F', .0, .70, 0), 'Enamel_ArmorDark': ('#1D2E25', .0, .66, 0), 'Enamel_Dock': ('#6B6F72', .0, .50, 0),
    'Steel_Corrugated':    ('#8F979C', 1., .46, 0), 'Steel_Tread': ('#7F888E', .5, .50, 0), 'Wood_Pallet': ('#C49A62', .0, .30, 0),
    'Glow_Sodium':         ('#FF9530', .0, .5, 6), 'Glow_Headlight': ('#FFF2CC', .0, .5, 7), 'Glow_TailRed': ('#FF3020', .0, .5, 5),
    # W3 The Lucky Lagoon: purple lacquer, patterned casino carpet, neon, felt, chips
    'Enamel_Lagoon':       ('#2A1446', .0, .80, 0), 'Enamel_LagoonDeep': ('#170A2A', .0, .84, 0), 'Enamel_Aqua': ('#1BB3B0', .0, .74, 0), 'Enamel_AquaGlow': ('#2FD8E0', .0, .8, 2.2),
    'Fabric_Carpet':       ('#2C0D3E', .0, .10, 0), 'Fabric_CarpetTeal': ('#0C5560', .0, .10, 0), 'Fabric_CarpetGold': ('#B07C1A', .0, .10, 0), 'Fabric_CarpetPink': ('#9A2262', .0, .10, 0),
    'Fabric_Felt':         ('#0F6B47', .0, .12, 0), 'Velvet_Purple': ('#55206E', .0, .12, 0), 'Chrome_Smoke': ('#3A3346', 1., .92, 0),
    'Plastic_Green':       ('#1E9A55', .0, .74, 0), 'Plastic_Purple': ('#6A2AA8', .0, .74, 0),
    'Glow_Magenta':        ('#FF3ACB', .0, .5, 7), 'Glow_Cyan': ('#38EEFF', .0, .5, 7), 'Glow_Bulb': ('#FFE6A6', .0, .5, 8),
    # W4 The Press Hall: press green, glazed tile, cast iron, copper steam, uncut sheets, ink
    'Enamel_Press':        ('#1E5C40', .0, .72, 0), 'Enamel_PressDark': ('#0F3324', .0, .68, 0), 'Enamel_Tile': ('#EDE6CF', .0, .84, 0), 'Enamel_TileGreen': ('#2F7A58', .0, .84, 0),
    'Paper_Sheet':         ('#D7E5C3', .0, .26, 0), 'Ink_Green': ('#103B27', .0, .70, 0), 'Glow_Furnace': ('#FF7A2A', .0, .5, 6),
    'Enamel_TileShadow':   ('#5E5A48', .0, .50, 0), 'Enamel_PaneGlow': ('#BFE6B4', .0, .60, 1.4),
    # W5 The Reserve: white and rose marble, lapis, rich gold
    'Marble_White':        ('#F0EBE2', .0, .88, 0), 'Marble_Rose': ('#D6AF9F', .0, .86, 0), 'Marble_Lapis': ('#1E3D86', .0, .90, 0),
    'Gold_Rich':           ('#F2B630', 1., .90, 0), 'Gold_Pale': ('#E9CF86', 1., .80, 0), 'Glow_Gold': ('#FFC65A', .0, .5, 7),
    'Enamel_Laylight':     ('#F6DFA8', .0, .60, 1.6),
    # bundles2.py extra parts (evidence bag, label, tag, $20 strap)
    'Plastic_Bag':         ('#D4ECF0', .0, .92, 0), 'Paper_Label': ('#F2EFE4', .0, .30, 0), 'Paper_TagRed': ('#D3242E', .0, .34, 0), 'Paper_Strap20': ('#7B4CB0', .0, .36, 0), 'Paper_StrapCasino': ('#1C1424', .0, .40, 0),
}
PALETTE.update(WINGS)

if __name__ == '__main__' or ('-P' in sys.argv and os.path.basename(sys.argv[sys.argv.index('-P')+1]) == 'pal_wings.py'):
    import json
    out = os.path.join(ROOT, 'game', 'Assets', 'Art', 'palette_wings.json')
    with open(out, 'w') as f: json.dump({'items': [{'name': n, 'hex': h, 'metal': m, 'smooth': s, 'emit': e} for n, (h, m, s, e) in WINGS.items()]}, f, indent=1)
    print('WROTE', out, len(WINGS))
