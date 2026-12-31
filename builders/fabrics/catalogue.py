"""What each pattern is called, how large it is, how it repeats, and the colours it is offered in."""

import fabric_patterns as F

THREAD = {"R": "coverage", "G": "height", "B": "cord", "A": "tone"}
BAND = {"R": "coverage", "G": "height", "B": "open-ground", "A": "piping"}
MEANING = {
    "coverage": "Thread coverage. 0 is open, 255 is solid. Used as straight alpha in the lace and sheer base colours.",
    "height": "Relative height of the surface. 0 is lowest. See reliefMm for the depth used in normal.png.",
    "cord": "Raised cord or outline.",
    "tone": "Slow, slight variation in tone. Mid-grey is neutral.",
    "open-ground": "Plain cloth showing between the metallic threads.",
    "piping": "The raised lines along both long edges.",
    "beaded-thread": "Coverage of the beaded metallic thread.",
    "stars": "Coverage of the eight-point stars.",
    "sparkles": "Coverage of the tiny scattered sparkles.",
    "light-yarn": "Light yarn over dark. 0 is dark yarn, 255 is light.",
    "flecks": "Scattered short fibres in a third colour.",
}


def band(ground, metal):
    return {"ground": ground, "metal": metal}


def lace(thread, cord, backing):
    """backing is only used behind the swatch picture; it is not in any map."""
    return {"thread": thread, "cord": cord, "backing": backing}


PATTERNS = {
    "tw-constellation-embroidery": {
        "name": "Constellation embroidery",
        "family": "embroidery",
        "make": F.constellation_embroidery,
        "repeat": "both",
        "relief": 0.5,
        "channels": {
            "R": "beaded-thread",
            "G": "stars",
            "B": "sparkles",
            "A": "height",
        },
        "tags": [
            "embroidery",
            "stars",
            "constellation",
            "night sky",
            "metallic thread",
            "all-over",
        ],
        "description": "Branching beaded constellations, eight-point stars and scattered sparkles. The layout is irregular, with no visible grid.",
        "direction": "Stars stand upright, long arm along v. Use one way up.",
        "colours": {
            "midnight-gold": {
                "ground": "#24335f",
                "thread": "#c99a58",
                "star": "#f0d49c",
                "sparkle": "#b9c3e6",
            },
            "plum-silver": {
                "ground": "#4a2b45",
                "thread": "#a9a4b4",
                "star": "#e9e6ee",
                "sparkle": "#c9a9c4",
            },
            "ivory-indigo": {
                "ground": "#ece3d2",
                "thread": "#4a5a8c",
                "star": "#2c3a68",
                "sparkle": "#b08a4e",
            },
        },
    },
    "tw-star-and-moon-border": {
        "name": "Star and moon border",
        "family": "band",
        "make": F.star_and_moon_border,
        "repeat": "u",
        "relief": 0.5,
        "channels": BAND,
        "tags": [
            "trim",
            "border",
            "stars",
            "moon",
            "metallic thread",
            "embroidery",
            "edging",
        ],
        "description": "Two crossing cords form pointed cells holding stars, crescents and a small four-petal flower, on a laid metallic ground with piped edges.",
        "direction": "Runs along u. The frame mirrors top to bottom; the crescents do not.",
        "colours": {
            "midnight-gold": band("#26345e", "#d0a25f"),
            "forest-copper": band("#27402f", "#c4824f"),
            "ivory-gold": band("#efe6d3", "#b98a3f"),
        },
    },
    "tw-star-brocade-band": {
        "name": "Star brocade band",
        "family": "band",
        "make": F.star_brocade_band,
        "repeat": "u",
        "relief": 0.5,
        "channels": BAND,
        "tags": [
            "trim",
            "brocade",
            "band",
            "ribbon",
            "stars",
            "metallic thread",
            "scrolls",
        ],
        "description": "Open metallic frames and eight-point stars linked by curling scrolls along plain cloth, with a row of small studs inside each piped edge.",
        "direction": "Runs along u and mirrors top to bottom.",
        "colours": {
            "midnight-gold": band("#26345e", "#d0a25f"),
            "garnet-gold": band("#5a1f2b", "#d3a660"),
            "charcoal-silver": band("#34363b", "#b9bcc4"),
        },
    },
    "tw-garden-flower-lace": {
        "name": "Garden flower lace",
        "family": "lace",
        "make": lambda: F.floral_lace("garden"),
        "repeat": "both",
        "relief": 0.35,
        "channels": THREAD,
        "tags": ["lace", "floral", "net", "corded", "vines", "sheer", "all-over"],
        "description": "Ruffled blossoms, corded leaves and curling vines on fine six-sided net. Petals thin towards the middle.",
        "direction": "No strict way up. Keep the two axes at the same scale so the net stays regular.",
        "colours": {
            "shell": lace("#f3d9cc", "#fbeae0", "#8a5f58"),
            "ivory": lace("#efe6d4", "#fbf6ea", "#5f7168"),
            "black": lace("#3b3436", "#171315", "#d8c4b8"),
        },
    },
    "tw-scrolling-flower-lace": {
        "name": "Scrolling flower lace",
        "family": "lace",
        "make": lambda: F.floral_lace("scroll"),
        "repeat": "both",
        "relief": 0.35,
        "channels": THREAD,
        "tags": ["lace", "floral", "net", "scroll", "corded", "sheer", "all-over"],
        "description": "Broad scalloped scrolls and open-petalled flowers with heavy cords. A larger net fills the windows inside the motifs.",
        "direction": "No strict way up. Keep the two axes at the same scale so the net stays regular.",
        "colours": {
            "black": lace("#4a3b40", "#1c1418", "#c9aaa0"),
            "ivory": lace("#efe6d4", "#fbf6ea", "#5f7168"),
            "wine": lace("#6d2f3e", "#43131f", "#dcc6b6"),
        },
    },
    "tw-flower-scallop-edging": {
        "name": "Flower scallop edging",
        "family": "lace",
        "make": lambda: F.lace_edging("flower"),
        "repeat": "u",
        "relief": 0.35,
        "channels": THREAD,
        "edging": True,
        "tags": ["trim", "lace", "edging", "scallop", "floral", "picot", "net"],
        "description": "Six scallops to the repeat, each holding a five-petal flower and open leaves on net. Small picot loops follow the edge.",
        "direction": "Runs along u. v=0 is the straight sewn edge; the scallops point towards +v.",
        "colours": {
            "ivory": lace("#f6e6d2", "#fff5e6", "#a88468"),
            "white": lace("#f1f2f2", "#ffffff", "#6f8290"),
            "black": lace("#3a2d32", "#171013", "#e0c4b4"),
        },
    },
    "tw-garland-scallop-edging": {
        "name": "Garland scallop edging",
        "family": "lace",
        "make": lambda: F.lace_edging("garland"),
        "repeat": "u",
        "relief": 0.35,
        "channels": THREAD,
        "edging": True,
        "tags": ["trim", "lace", "edging", "scallop", "floral", "garland", "picot"],
        "description": "Five broad scallops to the repeat, with six-petal flowers, solid leaves and a heavy corded garland on net.",
        "direction": "Runs along u. v=0 is the straight sewn edge; the scallops point towards +v.",
        "colours": {
            "black": lace("#3a2d32", "#171013", "#e9c4b4"),
            "ivory": lace("#f3e7d3", "#fff8ea", "#7a6a5e"),
            "wine": lace("#6d2f3e", "#43131f", "#e3cdbd"),
        },
    },
    "tw-eyelet-scallop-edging": {
        "name": "Eyelet scallop edging",
        "family": "lace",
        "make": lambda: F.lace_edging("eyelet"),
        "repeat": "u",
        "relief": 0.35,
        "channels": THREAD,
        "edging": True,
        "tags": ["trim", "edging", "eyelet", "broderie", "cotton", "scallop"],
        "description": "Ten small scallops to the repeat in plain cotton, with stitched round and leaf-shaped eyelets.",
        "direction": "Runs along u. v=0 is the straight sewn edge; the scallops point towards +v.",
        "colours": {
            "white": lace("#f7efe6", "#fffaf4", "#b98d74"),
            "sky": lace("#c3d6de", "#e2eef2", "#6c7f88"),
            "rose": lace("#eac6c4", "#f7e0dc", "#8d6664"),
        },
    },
    "tw-sprig-stripe-sheer": {
        "name": "Sprig stripe sheer",
        "family": "lace",
        "make": lambda: F.patterned_sheer("stripe"),
        "repeat": "both",
        "relief": 0.15,
        "channels": THREAD,
        "tags": ["sheer", "knit", "stripe", "lace", "hosiery", "all-over"],
        "description": "Lengthwise lace bands of crossing cords and small sprigs, separated by plain sheer knit with fine stitched lines.",
        "direction": "Bands run along v, the lengthwise grain.",
        "colours": {
            "cocoa": lace("#8c6a60", "#6f4f48", "#e2c3b0"),
            "ivory": lace("#e9dfcd", "#f8f2e4", "#8f7466"),
            "black": lace("#352d30", "#171315", "#d9bba9"),
        },
    },
    "tw-diamond-flower-sheer": {
        "name": "Diamond flower sheer",
        "family": "lace",
        "make": lambda: F.patterned_sheer("diamond"),
        "repeat": "both",
        "relief": 0.15,
        "channels": THREAD,
        "tags": [
            "sheer",
            "knit",
            "diamond",
            "lattice",
            "floral",
            "hosiery",
            "all-over",
        ],
        "description": "A fine stitched lattice on sheer knit, with a small flower where the lines cross.",
        "direction": "Flowers stand upright, petals towards the top of the picture.",
        "colours": {
            "black": lace("#352a2f", "#171013", "#d3ab9b"),
            "navy": lace("#2f3a55", "#161e33", "#d8c3b4"),
            "ivory": lace("#e9dfcd", "#f8f2e4", "#8f7466"),
        },
    },
    "tw-herringbone-tweed": {
        "name": "Herringbone tweed",
        "family": "tweed",
        "make": F.herringbone_tweed,
        "repeat": "both",
        "relief": 0.5,
        "channels": {"R": "light-yarn", "G": "height", "B": "flecks", "A": "tone"},
        "tags": ["wool", "tweed", "herringbone", "weave", "flecked", "all-over"],
        "description": "Plump two-tone yarn in 6 mm herringbone wales, with uneven tone and a few pale flecks.",
        "direction": "Wales run along v, the lengthwise grain.",
        "colours": {
            "wine": {"dark": "#54202f", "light": "#96616a", "fleck": "#c79a92"},
            "moss": {"dark": "#39402b", "light": "#7d8460", "fleck": "#c6b27c"},
            "slate": {"dark": "#2f3840", "light": "#7b868d", "fleck": "#c4b8a6"},
        },
    },
    "tw-cherry-blossom-print": {
        "name": "Cherry blossom print",
        "family": "print",
        "make": F.cherry_blossom,
        "repeat": "both",
        "relief": None,
        "channels": None,
        "tags": [
            "print",
            "floral",
            "cherry blossom",
            "watercolour",
            "spring",
            "petals",
            "all-over",
        ],
        "description": "Clusters of pale five-petal blossoms and loose petals over a watercolour wash.",
        "direction": "Tossed layout with no way up.",
        "colours": {
            "rose": F.BLOSSOM_ROSE,
            "dusk-blue": {
                "ground": ("#a9bccb", "#7890a8"),
                "tide": "#6d86a0",
                "petals": ("#fbfaf7", "#eaf0f3", "#cfdde6"),
                "shade": "#8ea6bd",
                "deep": "#4d6785",
                "pollen": "#c9a55e",
            },
            "apricot": {
                "ground": ("#f6d9b4", "#e8b382"),
                "tide": "#dfa56f",
                "petals": ("#fffaf0", "#fdeed9", "#f8d9b3"),
                "shade": "#dc9a68",
                "deep": "#b06a3f",
                "pollen": "#a87a34",
            },
        },
    },
}


def metadata(info):
    """Model Kit credit, name and order shared by the flat artwork and GLB swatches."""
    id_ = info["id"]
    p = PATTERNS[id_]
    mm = info["sizeMm"]["width"], info["sizeMm"]["height"]
    both = info["repeats"]["v"]
    return {
        "id": id_,
        "kind": "model",
        "name": p["name"],
        "category": "Materials",
        "alsoIn": ["Textiles"],
        "section": "Fabric patterns",
        "tags": p["tags"],
        "description": p["description"]
        + (
            f" Repeats every {mm[0]:g} × {mm[1]:g} mm."
            if both
            else f" {mm[1]:g} mm deep, repeating every {mm[0]:g} mm along its length."
        ),
        "origin": "original",
        "source": "Thimblewick",
        "credit": "Thimblewick workshop",
        "license": "CC0-1.0",
        "createdFor": "Thimblewick",
        "scale": "Metres, Y up.",
        "sourcedInputs": [],
        "provenance": "Drawn by code. No scanned, photographed or traced artwork.",
        "defaultState": next(iter(p["colours"])),
        "states": [
            {
                "id": w,
                "name": (
                    w.replace("-", " and ").capitalize()
                    if p["family"] in ("embroidery", "band")
                    else w.replace("-", " ").capitalize()
                ),
                "description": f"The {w.replace('-', ' and ') if p['family'] in ('embroidery', 'band') else w.replace('-', ' ')} colourway.",
            }
            for w in p["colours"]
        ],
    }
