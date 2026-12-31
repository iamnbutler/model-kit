"""Flat eyes for the tavern's guests. They open, droop, close and smile on the same few points, so one look can turn into another."""

from handpaint import np, pi


def eye(how, n=17):
    """An eye as rows across it, in halves of its width and height, with how far it stands off the skin in metres.

    how(u) gives where its lower and its upper rim lie for a place across it.
    """
    u = -np.cos(np.linspace(0, pi, n))
    low, high = how(u)
    rows = []
    for v, lift in ((-1.0, 0.0012), (-0.72, 0.0046), (0.0, 0.0062), (0.72, 0.0046), (1.0, 0.0012)):
        # The ends close up like the rim.
        rows.append(np.column_stack((u, (low + high) / 2 + (high - low) / 2 * v, 0.0012 + (lift - 0.0012) * np.sqrt(1 - u * u))))
    return np.array(rows)


def full(u):
    c = np.sqrt(np.maximum(1 - u * u, 0))
    return -c, c


def heavy(u):
    """The lid comes halfway down, with soft corners."""
    c = np.sqrt(np.maximum(1 - u * u, 0))
    return -c, -np.log(np.exp(-14 * c) + np.exp(-14 * (0.10 + 0 * c))) / 14 + np.log(2) / 14 * (1 - np.abs(u)) ** 2


def drowsy(u):
    """Part of the way from open to heavy."""
    return tuple(a + 0.45 * (b - a) for a, b in zip(full(u), heavy(u)))


def lidded(u):
    """Closed."""
    c = np.sqrt(np.maximum(1 - u**4, 0))
    return -0.16 * (1 - u * u) - 0.11 * c, -0.16 * (1 - u * u) + 0.11 * c


def glad(u):
    """Closed in a smile."""
    arc, c = 0.92 * (1 - u * u) - 0.42, np.sqrt(np.maximum(1 - u**6, 0))
    return arc - 0.17 * c, arc + 0.17 * c


__all__ = ["drowsy", "eye", "full", "glad", "heavy", "lidded"]
