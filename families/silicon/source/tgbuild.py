"""Flatten nested components before hinting."""
import copy


def flatten_nested(f):
    """Replace a component that is itself a composite by that composite's own components (offsets added),
    so no glyph has nested components. All components here are plain translations."""
    glyf = f['glyf']; done = []
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if not gl.isComposite():
            continue
        changed = True
        while changed:
            changed = False
            new = []
            for c in gl.components:
                sub = glyf[c.glyphName]
                if sub.isComposite():
                    assert not hasattr(c, 'transform')
                    for sc in sub.components:
                        assert not hasattr(sc, 'transform')
                        n = copy.deepcopy(sc); n.x += c.x; n.y += c.y
                        new.append(n)
                    changed = True
                else:
                    new.append(c)
            gl.components = new
            if changed and g not in done:
                done.append(g)
        gl.recalcBounds(glyf)
    return done
