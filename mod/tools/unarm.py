"""Leonardo's swords taken out of one of his frames (its pens as the frame draws them): the turtles' sets with the other
game's weapon in hand show his hurt and knocked-down frames, and his jumps, without them, in their own colours, as
that game's characters show no weapon in theirs (build_simpsons.py, Unarmed). A sword is a long thin stroke of its
greys, with the black outline along it where nothing of the turtle is beside it, and its shadow a long thin stroke of
the shadow pen"""
import numpy as np

# by turtle (Leonardo's, the one whose frames are used): the weapon's pens, how long a stroke of them is at the
# least, how thick at the most, and the pens of its shading, taken within two pixels of what is taken
WEAPON_PENS = {0: ((12, 13, 14), 9, 3, ())}
SHADOW_STROKE = 12              # (a weapon's shadow: a thin stroke of the shadow pen, 15, at least this long)


def regions(mask):
    seen = np.zeros(mask.shape, bool)
    found = []
    h, w = mask.shape
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, ys, xs = [(y0, x0)], [], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            ys.append(y); xs.append(x)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    a, b = y + dy, x + dx
                    if 0 <= a < h and 0 <= b < w and mask[a, b] and not seen[a, b]:
                        seen[a, b] = True
                        stack.append((a, b))
        found.append((np.array(ys), np.array(xs)))
    return found


def near(mask):
    out = mask.copy()
    out[1:] |= mask[:-1]; out[:-1] |= mask[1:]; out[:, 1:] |= mask[:, :-1]; out[:, :-1] |= mask[:, 1:]
    return out


def thick_part(mask, size):
    """what of the mask a square of 'size' fits in (its opening)"""
    h, w = mask.shape
    fits = np.zeros(mask.shape, bool)
    for y in range(h - size + 1):
        for x in range(w - size + 1):
            if mask[y:y + size, x:x + size].all():
                fits[y:y + size, x:x + size] = True
    return fits


def strokes(mask, thickest, length):
    """the long thin strokes of a mask"""
    thin = mask & ~thick_part(mask, thickest + 1)
    gone = np.zeros(mask.shape, bool)
    for ys, xs in regions(thin):
        if max(ys.max() - ys.min(), xs.max() - xs.min()) + 1 >= length:
            gone[ys, xs] = True
    return gone


def weapon_of(pens, turtle):
    """where the turtle's weapon is in the frame's pens"""
    wanted, length, thickest, shading = WEAPON_PENS[turtle]
    gone = strokes(np.isin(pens, wanted), thickest, length)
    for _ in range(2):
        gone |= near(gone) & np.isin(pens, wanted + shading) & ~thick_part(np.isin(pens, wanted + shading), thickest + 1)
    gone |= strokes(pens == 15, 2, SHADOW_STROKE)
    body = np.isin(pens, range(2, 12)) & ~gone
    gone |= near(gone) & (pens == 1) & ~near(body)          # (its outline, where nothing of the turtle is beside it)
    return gone
