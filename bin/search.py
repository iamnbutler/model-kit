"""Prefix and synonym search, with metrics taken from the selected state."""

import re
import unicodedata

from budgets import FILTERS
from catalog import SHELVES, categories, check_id, select, views
from glb import require

# Order of the first models and recipes in the gallery.
FEATURED = """
    tw-copper-kettle lb-sulphur lb-canal-houseboat vale-field-strawberry
    tw-ribbon-top-hat roof-lunar-book lb-carrier-cycle tw-lattice-pie
    tw-sage-chair striped-hot-air-balloon lb-swallow-pot lb-lacquer-fan
    tw-heartleaf-planter tw-tripod-telescope canvas-sail-windmill lb-yellow-water-lily
    tw-village-postbox tw-two-planet-orrery tw-autumn-broadleaf lb-storm-light
    vale-red-bandbox tw-rocking-duck tw-bakery-sign lb-red-hibiscus
    tw-blue-shutter-cottage lb-velvet-pincushion lb-mallard-hen coast-steam-engine
    vale-pocket-watch tw-window-box lb-lifebuoy tw-daisy-flowerpot
    coast-silk-dress arched-footbridge tw-utensil-crock wk-smiths-forge
    tw-leather-ankle-boots tw-dented-watering-can lb-cut-ink tw-neighbourhood-cinema
    vale-clawfoot tw-pink-blossom-tree wk-produce-stall coast-banquette
    lb-rosette-bun lb-eaves-swallow tw-iron-cookstove tw-rose-bow-hat
    barrel-roof-glasshouse lb-gilt-snips tw-flower-bucket seaside-pocket-guide
    lb-counter-bell tw-sage-chest-of-drawers lb-pocket-colours lb-swallow-cup
    coast-park-bench lb-river-willow tw-river-fish wk-tower-windmill
    lb-pinwheel-quilt tw-fingerpost lb-moss-milk-jug tw-planetary-table
    lb-sun-sandal lb-wisteria pond-yacht lb-cobalt-pot
    lb-willow-workbasket wk-roadside-toll-gate coast-sunglasses tw-petal-window
    lb-mallard-chick vale-slippers tw-oak-waterwheel hanging-opal-sconce
    lb-bridge-plate tw-open-river-skiff tw-pleated-bedside-lamp roof-wool-fold
    tw-apple-tray tw-coloured-pencils lb-reed-jardiniere rope-suspension-bridge
    coast-blossom-wax lb-treadle-wheel lb-bun-window lb-slip-bowl
    tw-gabled-birdhouse tw-jade-bell lb-fluted-drop tw-daisy-embroidery-hoop
    tw-green-porthole-door coast-bream lb-stem-vase tw-arched-mill-bridge
    witch-hollow beck-old-town willow-cove lb-wisteria-landing
    stargazers-roof
    window-table-carriage lb-alpine-pass millinery-shop picnic
    lb-larch-falls wk-hamlet breakfast-table watch-room writing-nook
    tea-service lb-wisteria-arbour coast-express tiled-range
    lb-mixed-wildflowers beck-twin-arches flower-cart lb-by-post
    floral-bed lb-workshop-clock lb-pottery-display double-six
""".split()
RANK = {key: i for i, key in enumerate(FEATURED)}
# In a category, introduce the different sections before the usual shelf picks.
# Keep the library home page and the order of unrelated categories intact.
CATEGORY_PICKS = """
    lb-high-falls lb-dripstone-cave lb-shell-beach lb-rolling-downs
    lb-alpine-pasture lb-larch-falls lb-sandstone-defile lb-mineral-spring
    lb-beaver-lake lb-shepherd-pass lb-karst-passage lb-stair-cascade
    lb-willow-roots lb-forest-floor lb-terraced-hill lb-split-bluff
    lb-peat-bog lb-brook-landing lb-rock-pools lb-wind-ridge
    lb-lava-field lb-plunge-basin lb-crag-road lb-valley-crossing
    lb-lake-skerry lb-mesa-butte lb-clay-pan lb-oxbow-bend
    lb-oak-hollow lb-long-pass lb-forest-springs lb-brook-mouth
    lb-crabapple lb-brook-falls lb-meadow-spray lb-glacial-erratic
    lb-trail-fork lb-cotton-grass lb-nurse-log lb-lady-fern lb-fly-agarics
    lb-orchard-year lb-sulphur lb-brook-crossing lb-golden-larch lb-moor-heather
    lb-red-rock-arch lb-foxglove lb-field-edge lb-brook-walk lb-waterfall-pool
    lb-mixed-wildflowers lb-blue-spruce lb-wood-bluebell lb-cushion-moss lb-trail-bend
    lb-organ-pipes lb-oak-stump lb-duck-pond lb-sugar-maple lb-dandelion lb-river-sedge
    lb-pasture-oak lb-gneiss-cleft lb-meadow-pond lb-heather-outcrop
""".split()
CATEGORY_RANK = {key: i - len(CATEGORY_PICKS) for i, key in enumerate(CATEGORY_PICKS)}
SYNONYMS = (
    "couch sofa".split(),
    "cup mug".split(),
    "lantern lamp light".split(),
    "faucet tap".split(),
    "umbrella parasol".split(),
    "domino dominos dominoes".split(),
    "jug pitcher".split(),
    "wood wooden timber".split(),
    "boat ship".split(),
    "suitcase luggage".split(),
    "rug carpet".split(),
    "pillow cushion".split(),
    "shelves shelf".split(),
    "spectacles glasses".split(),
    "pull handle".split(),
    "ceramic pottery".split(),
    "fabric textile cloth".split(),
    "stream brook".split(),
    "geese goose".split(),
    "bookshelf bookcase".split(),
    "wardrobe armoire".split(),
    "dock jetty pier".split(),
    "drip droplet".split(),
    "trousers pants".split(),
    "bike bicycle".split(),
    "path trail footpath".split(),
    "airplane aeroplane".split(),
    "sky skies skybox skydome".split(),
    "color colour".split(),
    "armor armour".split(),
)
# Include subtypes when searching by a broader term.
GENERAL = {
    "animal": "bird cat chicken duck fox fish goose otter pig".split(),
    "metal": "aluminium brass bronze copper gold iron pewter silver steel tin".split(),
    "seat": "bench chair stool".split(),
    "plant": "flower foliage herb".split(),
    "boat": "ferry skiff yacht".split(),
    "vessel": "jar jug vase".split(),
    "ceramic": "china porcelain stoneware".split(),
    "crockery": "ceramic china porcelain".split(),
}


def tokens(text):
    plain = unicodedata.normalize("NFD", text.casefold())
    return re.findall(r"[^\W_]+", "".join(c for c in plain if not unicodedata.combining(c)))


def aliases(row):
    words = set(tokens(" ".join([row["name"], *row["tags"], *row["materials"], *row["styles"]])))
    matches = {w for group in SYNONYMS if words.intersection(group) for w in group}
    for tag in row["tags"]:
        if tag.endswith("y") and not tag.endswith(("ay", "ey", "oy")):
            matches.add(tag[:-1] + "ies")
        elif not tag.endswith("s"):
            matches.add(tag + ("es" if tag.endswith(("ch", "sh", "x")) else "s"))
    if row["category"] == "Materials":
        matches.add("textures")
    if row["category"] == "Backdrops":
        matches.update(("backgrounds", "panorama"))
    return sorted(matches | {w for w, terms in GENERAL.items() if words.intersection(terms)})


def score(row, phrase, words, state):
    if not words or row["id"] == phrase:
        return -2
    if row["name"].casefold() == phrase:
        return -1
    choices = row.get("states") if not state else None
    subjects = (word for choice in (choices or [row]) for word in choice.get("subjects", []))
    fields = [row["name"], row["id"], " ".join(row["tags"]), " ".join((*categories(row), row["section"])),
              " ".join(row["materials"] + row["styles"]), " ".join(aliases(row)),
              " ".join(subjects), row["description"], row.get("createdFor", ""),
              *[s["name"] + " " + s["description"] for s in row.get("states", [])],
              row.get("source", ""), row.get("credit", "")]
    groups = [tokens(f) for f in fields]
    total = 0
    for word in words:
        for index, group in enumerate(groups):
            if any(t.startswith(word) for t in group):
                total += index
                break
        else:
            return None
    return total


def find(rows, query="", *, scope="models", category=None, section=None, tags=(), state=None, stateful=False,
         materials=(), styles=(), origin=None, animated=False, max_triangles=None, max_bytes=None, cost=None, limit=24, offset=0):
    require(scope in ("all", *SHELVES.values()), "unknown scope")
    require(origin in (None, "original", "sourced"), "unknown origin")
    require(limit >= 0 and offset >= 0, "negative limit or offset")
    family = None
    terms = []
    for term in query.casefold().split():
        if term.startswith("state:"):
            value = check_id(term[6:])
            require(state is None or state == value, "conflicting state filters")
            state = value
        elif term.startswith("family:"):
            family = check_id(term[7:])
        elif term.startswith("cost:"):
            cost = term[5:]
        elif term in ("stateful", "has:states"):
            stateful = True
        else:
            terms.append(term)
    require(cost is None or cost in FILTERS, "unknown cost level")
    prefix = bool(terms) and terms[0] in ("sourced", "original", "originals")
    if prefix:
        requested = "sourced" if terms.pop(0) == "sourced" else "original"
        if origin and requested != origin:
            return []
        origin = requested
    kinds = set()
    kinds_by_name = {"models": "model", "mesh": "model", "geometry": "model",
                     "texture": "textures", "material": "materials"}
    while prefix and origin == "sourced" and terms:
        kind = kinds_by_name.get(terms[0], terms[0])
        if kind not in ("model", "textures", "materials", "animation", "other"):
            break
        kinds.add(kind)
        terms.pop(0)
    phrase = " ".join(terms)
    words = tokens(phrase)
    facets = {key: set(values) for key, values in
              (("tags", tags), ("materials", materials), ("styles", styles)) if values}

    def fits(view):
        if animated and not view["animated"]:
            return False
        if max_triangles is not None and view["triangles"] > max_triangles:
            return False
        if max_bytes is not None and view["sizeBytes"] > max_bytes:
            return False
        level = view.get("cost", {}).get("level", "none")
        return not cost or (level != "none" if cost == "any" else cost == level)

    matches = []
    for row in rows.values():
        if scope not in ("all", row["scope"]):
            continue
        if category and not any(c.casefold() == category.casefold() for c in categories(row)):
            continue
        if section and row.get("section", "").casefold() != section.casefold():
            continue
        if origin and (origin == "sourced") != (row["origin"] != "original"):
            continue
        if not kinds.issubset(row.get("sourcedInputs", [])) or any(
                not values.issubset(row[key]) for key, values in facets.items()):
            continue
        if family is not None and row.get("family") != family:
            continue
        if stateful and not row.get("states"):
            continue
        if state is not None and not any(s["id"] == state for s in row.get("states", [])):
            continue
        view = select(row, state)
        if not fits(view):
            # Prefer the default. With Animated, a lighter clip may also meet the budget.
            if state is not None or not animated:
                continue
            view = next((v for v in views(row) if fits(v)), None)
            if not view:
                continue
        rank = score(view if state else row, phrase, words, state)
        if rank is not None:
            featured = RANK.get(row["id"], 1000)
            if (category or section) and not query:
                featured = CATEGORY_RANK.get(row["id"], featured)
            matches.append((rank, featured, row["name"].casefold(), row["id"], view))
    return [item[-1] for item in sorted(matches)[offset:offset + limit if limit else None]]
