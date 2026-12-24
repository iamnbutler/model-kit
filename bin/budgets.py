"""Size indicators in the gallery. The default pose sets the size tier."""

# (yellow, red). Decimal MB matches the viewer's file sizes.
LIMITS = {
    "small": {"triangles": (3_000, 8_000), "sizeBytes": (1_000_000, 3_000_000)},
    "medium": {"triangles": (8_000, 20_000), "sizeBytes": (2_000_000, 6_000_000)},
    "building": {"triangles": (6_000, 8_000), "sizeBytes": (2_000_000, 6_000_000)},
    "large": {"triangles": (20_000, 50_000), "sizeBytes": (4_000_000, 12_000_000)},
}
LEVELS = ("none", "yellow", "red")
FILTERS = (*LEVELS, "any")


def tier(model):
    """Use the default pose for all states. Raising a lid must not raise the allowance."""
    span = max(model.get("dimensionsMeters") or (1,))
    if model["category"] == "Buildings":
        return "building"
    if span >= 4:
        return "large"
    return "small" if span <= 0.75 else "medium"


def assess(model, category=None):
    group = category or tier(model)
    limits = LIMITS[group]

    def grade(key):
        yellow, red = limits[key]
        return 2 if model[key] >= red else 1 if model[key] >= yellow else 0

    tris = grade("triangles")
    size = grade("sizeBytes")
    return {
        "tier": group,
        "level": LEVELS[max(tris, size)],
        "triangleLevel": LEVELS[tris],
        "fileLevel": LEVELS[size],
        "triangleThresholds": list(limits["triangles"]),
        "byteThresholds": list(limits["sizeBytes"]),
    }
