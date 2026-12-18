"""Convert the SDK regular drawing vocabulary to scalable ink and exact 20 px coverage."""

from fontTools.ttLib import newTable
from fontTools.ttLib.tables import E_B_L_C_ as location, E_B_D_T_ as bitmap
import pathops as sk
from fontTools.svgLib.path import parse_path
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
import xml.etree.ElementTree as ET


def outline(svg, em):
    # Reflect the SVG y axis about the top of the one-em cell.
    scale = em / 20
    root = ET.fromstring(svg)
    masks = {}

    def union(a, b):
        return sk.op(a, b, sk.PathOp.UNION)

    def shapes(elements, color):
        ink = sk.Path()
        for e in elements:
            tag = e.tag.split("}")[-1]
            if tag == "g":
                group = shapes(e, color)
                cut = masks[e.attrib["mask"][5:-1]]
                ink = union(ink, sk.op(group, cut, sk.PathOp.DIFFERENCE))
            elif tag == "path":
                path = sk.Path()
                parse_path(e.attrib["d"], TransformPen(path.getPen(), (scale, 0, 0, -scale, 0, em)))
                if e.get("fill") == color:
                    ink = union(ink, path)
                if e.get("stroke") == color:
                    cap = sk.LineCap.ROUND_CAP if e.get("stroke-linecap") else sk.LineCap.BUTT_CAP
                    path.stroke(scale * float(e.attrib["stroke-width"]), cap, sk.LineJoin.ROUND_JOIN, 4)
                    path.convertConicsToQuads(0.15)
                    ink = union(ink, path)
            else:
                raise ValueError(tag)
        return ink

    for mask in root.findall("{*}defs/{*}mask"):
        # The SDK masks subtract black shapes from an opaque white cell.
        if mask[0].tag != "{http://www.w3.org/2000/svg}rect" or mask[0].attrib != {
            "fill": "#fff",
            "width": "20",
            "height": "20",
        }:
            raise ValueError("unsupported mask background")
        masks[mask.attrib["id"]] = shapes(list(mask)[1:], "#000")
    result = shapes([n for n in root if not n.tag.endswith("}defs")], "currentColor")
    pen = TTGlyphPen(None)
    result.draw(Cu2QuPen(pen, 0.25, reverse_direction=True))
    return pen.glyph()


def strike(font, masks):
    # Consecutive SDK glyphs share one index. Fluent glyphs fall back to outlines.
    loc = font["EBLC"] = newTable("EBLC")
    data = font["EBDT"] = newTable("EBDT")
    loc.version = data.version = 2.0
    st = location.Strike()
    loc.strikes = [st]
    size = st.bitmapSizeTable
    size.colorRef = 0
    size.ppemX = size.ppemY = 20
    size.bitDepth = 8
    size.flags = 1
    size.hori = location.SbitLineMetrics()
    size.vert = location.SbitLineMetrics()
    for m in (size.hori, size.vert):
        for key in location.sstruct.getformat(location.sbitLineMetricsFormat)[1]:
            setattr(m, key, 0)
    size.hori.ascender = size.hori.widthMax = size.hori.maxBeforeBL = 20
    size.hori.caretSlopeNumerator = 1
    index = location.eblc_index_sub_table_1(None, None)
    index.indexFormat = index.imageFormat = 1
    index.names = list(masks)
    st.indexSubTables = [index]
    bitmaps = {}
    data.strikeData = [bitmaps]
    for name, mask in masks.items():
        b = bitmap.ebdt_bitmap_format_1(None, None)
        b.metrics = bitmap.SmallGlyphMetrics()
        b.metrics.width = b.metrics.height = b.metrics.Advance = b.metrics.BearingY = 20
        b.metrics.BearingX = 0
        b.imageData = mask
        bitmaps[name] = b
