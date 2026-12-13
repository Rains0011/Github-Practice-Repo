"""Writes tools/render/views_step17_P26.json (candle point lights chosen near each camera) and prints the render command."""
import json, os, math
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(R, "builds/sockets/P26_lights.json")))


def lights(focus, n=22, rmax=16.0, intensity=9.0, extra=()):
    d = sorted(L, key=lambda l: math.dist(l["pos"], focus))
    out = [{"p": l["pos"], "intensity": intensity * (0.7 + 0.5 * l["scale"]), "range": 14, "color": "#ffa24a"} for l in d[:n] if math.dist(l["pos"], focus) < rmax]
    return out + list(extra)


DARK = dict(bg="#08080b", env=0.05, hemi=0.12, sunIntensity=0.0, shadow=40, fog=0.02, far=200)
V = {}
V["nave_east"] = dict(title="P26 - nave looking east from the west door (eye 1.7 m)", sub="broken pews, clear central aisle, candles around the pool, chains and cages overhead",
                      eye=[-35.5, 0, 1.7], at=[10, 0, 3.2], fov=62, sunTarget=[0, 0, 5], lights=lights([-8, 0, 1], 30, 26, 14) + lights([5, 0, 1], 16, 12, 12), **DARK)
V["crossing_pool"] = dict(title="P26 - crossing and baptismal pool with candle shrine", sub="rim candles, floor ring, prickets, rubble at pier feet",
                          eye=[-4.5, -5.5, 1.9], at=[5, 0.5, 0.4], fov=64, sunTarget=[5, 0, 3], lights=lights([5, 0, 0.6], 36, 12, 10), **DARK)
V["chapel_coffins"] = dict(title="P26 - radiating chapel with open coffins", sub="hex coffins on stone biers, lid fallen, skeleton, candles, rubble",
                           eye=[31.0, -4.6, 1.6], at=[34.6, -7.8, 0.7], fov=66, sunTarget=[34, -7, 3], lights=lights([34, -7.5, 0.8], 26, 10, 9), **DARK)
V["chains_up"] = dict(title="P26 - hanging chains and gibbet cages (looking up in the nave)", sub="chains touch vault bosses, cages above 3 m",
                      eye=[-14.5, -4.0, 1.7], at=[-17.5, 0, 11.5], fov=70, sunTarget=[-17, 0, 10], lights=lights([-14.5, -2, 1], 14, 10, 8), **dict(DARK, fog=0.012))
V["aisle_collapse"] = dict(title="P26 - aisle bay with collapse heap and fallen rib", sub="feature heap against the north aisle wall (1.15 m)",
                           eye=[-5.8, 7.2, 1.7], at=[-10.5, 9.5, 0.6], fov=66, sunTarget=[-10, 9, 3], lights=lights([-8, 8, 0.8], 20, 12, 10), **DARK)
V["plan_top"] = dict(title="P26 - plan, top-down (clipped at z 4 m)", sub="central aisle |y|<2 stays clear",
                     eye=[0, 0, 120], at=[0, 0, 0], ortho=52, clip={"n": [0, -1, 0], "c": 4.0}, bg="#14141a", env=0.5, hemi=1.1, sunIntensity=1.6, sunDir=[3, -4, 14], sunTarget=[0, 0, 0], shadow=45, far=300)
json.dump(V, open(os.path.join(R, "tools/render/views_step17_P26.json"), "w"), indent=1)
