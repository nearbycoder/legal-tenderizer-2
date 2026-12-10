"""Extra palette entries for the sequel's machines (rides.py, claw.py, works.py, cannon.py).
Same format as common.PALETTE: name: (hex, metallic, smoothness, emission)."""
from common import PALETTE
PALETTE.update({
    'Tread':            ('#2C2833', .35, .38, 0),   # moulded track pads / tyres with a little metal sheen
    'Belt':             ('#33303A', .0, .30, 0),    # conveyor belt rubber (UVs run along its length in metres)
    'Enamel_Green':     ('#2E9461', .0, .72, 0),    # money-green deco enamel for the Harvester
    'Enamel_GreenDark': ('#17553D', .0, .64, 0),
    'Gabardine':        ('#A0814F', .0, .20, 0),    # Old Dime's trench coat
    'Glow_Red':         ('#FF3B30', .0, .5, 5),     # marquee chaser bulbs, tail lamps
})
