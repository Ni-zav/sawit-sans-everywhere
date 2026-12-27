"""Build the four Sawit Sans styles: Inter's shapes for that style + Sawit Sans's phrase rules.

Sawit Sans ships only a Regular, and Chrome can't fake bold or italic on a colour font.
Usage: python tools/make_styles.py SawitSans.ttf Inter-Bold.ttf fonts/SawitSans-Bold.woff2
"""

import copy
import sys

from fontTools import subset
from fontTools.colorLib.builder import buildCOLR
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

# Geometry constants matching nairkivm/sawit-sans (src/sawit_sans/glyphs.py).
GROUND_TOP = -0.305
GROUND_THICKNESS = 0.034
GROUND_OVERLAP = 0.012
PALM_SPACING = 0.31
TEXT_COLOR = 0xFFFF

PAIR_POS = 2
EXTENSION = 9


def _draw_cw(pen, points):
    """Draw a clockwise polygon contour (matching TrueType fill winding)."""
    area = sum(
        a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])
    )
    if area > 0:
        points = points[:1] + points[:0:-1]
    pen.moveTo(points[0])
    for pt in points[1:]:
        pen.lineTo(pt)
    pen.closePath()


def ground_glyph(width, upm):
    top = round(GROUND_TOP * upm)
    bottom = round((GROUND_TOP - GROUND_THICKNESS) * upm)
    right = width + round(GROUND_OVERLAP * upm)
    pen = TTGlyphPen(None)
    _draw_cw(pen, [(0, bottom), (0, top), (right, top), (right, bottom)])
    return pen.glyph()


def palm_positions(width, upm):
    count = max(1, round(width / (upm * PALM_SPACING)))
    return [round(width * (i + 0.5) / count) for i in range(count)]


def composite(parts, known):
    pen = TTGlyphPen(known)
    for name, x in parts:
        pen.addComponent(name, (1, 0, 0, 1, x, 0))
    return pen.glyph()


def find_palm_glyph(font, colr_layers):
    """Locate the palm-tree glyph inside SawitSans's existing kebun composites."""
    glyf = font["glyf"]
    for layers in colr_layers.values():
        kebun_name = layers[0].name
        kebun = glyf[kebun_name]
        if kebun.isComposite() and len(kebun.components) >= 2:
            # Component 0 is the 1-contour ground bar; component 1+ is the palm tree.
            return kebun.components[1].glyphName
    raise RuntimeError("Could not locate palm glyph in SawitSans COLR/glyf tables.")


def _pair_subtables(gpos):
    for lookup in gpos.LookupList.Lookup:
        for subtable in lookup.SubTable:
            kind = lookup.LookupType
            if kind == EXTENSION:
                kind, subtable = subtable.ExtensionLookupType, subtable.ExtSubTable
            if kind != PAIR_POS:
                continue
            yield subtable


def _remap_and_extend_gpos(inter, sawit_cmap, flag_by_base, font):
    """Build kerning from the target Inter style and extend it to .flag twins."""
    inter_copy = copy.deepcopy(inter)
    opts = subset.Options(
        layout_features=["kern"],
        hinting=False,
        glyph_names=True,
        notdef_outline=True,
        name_IDs=["*"],
    )
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=list(sawit_cmap.keys()))
    sub.subset(inter_copy)

    if "GPOS" not in inter_copy or not inter_copy["GPOS"].table.LookupList:
        return

    inter_cmap = inter_copy.getBestCmap()
    name_map = {}
    for cp, sawit_g in sawit_cmap.items():
        if cp in inter_cmap:
            name_map[inter_cmap[cp]] = sawit_g

    gpos = copy.deepcopy(inter_copy["GPOS"])
    glyph_id = font.getGlyphID
    body = set(flag_by_base.keys())

    for subtable in _pair_subtables(gpos.table):
        if subtable.Format == 1:
            pair_sets = {}
            for old_first, ps in zip(subtable.Coverage.glyphs, subtable.PairSet):
                first = name_map.get(old_first)
                if not first:
                    continue
                new_records = []
                for rec in ps.PairValueRecord:
                    second = name_map.get(rec.SecondGlyph)
                    if not second:
                        continue
                    r1 = copy.copy(rec)
                    r1.SecondGlyph = second
                    new_records.append(r1)
                    if second in body:
                        r2 = copy.copy(rec)
                        r2.SecondGlyph = flag_by_base[second]
                        new_records.append(r2)
                if new_records:
                    new_records.sort(key=lambda r: glyph_id(r.SecondGlyph))
                    ps_new = copy.copy(ps)
                    ps_new.PairValueRecord = new_records
                    ps_new.PairValueCount = len(new_records)
                    pair_sets[first] = ps_new
                    if first in body:
                        pair_sets[flag_by_base[first]] = ps_new
            subtable.Coverage.glyphs = sorted(pair_sets, key=glyph_id)
            subtable.PairSet = [pair_sets[g] for g in subtable.Coverage.glyphs]
            subtable.PairSetCount = len(subtable.PairSet)
        elif subtable.Format == 2:
            cov = []
            for old_g in subtable.Coverage.glyphs:
                g = name_map.get(old_g)
                if g:
                    cov.append(g)
                    if g in body:
                        cov.append(flag_by_base[g])
            subtable.Coverage.glyphs = sorted(set(cov), key=glyph_id)

            for class_def in (subtable.ClassDef1, subtable.ClassDef2):
                remapped = {}
                for old_g, cls in class_def.classDefs.items():
                    g = name_map.get(old_g)
                    if g:
                        remapped[g] = cls
                        if g in body:
                            remapped[flag_by_base[g]] = cls
                class_def.classDefs = remapped

    font["GPOS"] = gpos


def update_name_table(font, inter):
    """Preserve Sawit Sans family metadata while adopting Regular/Bold/Italic style names."""
    subfamily = inter["name"].getDebugName(2) or "Regular"
    ps_suffix = subfamily.replace(" ", "")
    full_name = "Sawit Sans" if subfamily == "Regular" else f"Sawit Sans {subfamily}"
    ps_name = f"SawitSans-{ps_suffix}"

    version = font["name"].getDebugName(5) or "Version 1.0.0"
    ver_num = version.removeprefix("Version ").strip()

    updates = {
        1: "Sawit Sans",
        2: subfamily,
        3: f"{ver_num};{ps_name}",
        4: full_name,
        6: ps_name,
    }
    name_table = font["name"]
    for name_id, text in updates.items():
        name_table.setName(text, name_id, 3, 1, 0x409)


def build_style(sawit_path, inter_path, out_path):
    font = TTFont(sawit_path, recalcTimestamp=False)
    inter = TTFont(inter_path, recalcTimestamp=False)

    upm = font["head"].unitsPerEm
    if inter["head"].unitsPerEm != upm:
        raise ValueError(
            f"UPM mismatch: Sawit Sans ({upm}) vs Inter ({inter['head'].unitsPerEm})"
        )

    glyf, hmtx = font["glyf"], font["hmtx"]
    sawit_cmap = dict(font.getBestCmap())
    inter_cmap = inter.getBestCmap()
    inter_shapes = inter.getGlyphSet()

    # 1. Replace base letter shapes and advance widths with the target Inter style.
    for cp, sawit_g in sawit_cmap.items():
        inter_g = inter_cmap.get(cp)
        if not inter_g:
            continue
        flat, pen = DecomposingRecordingPen(inter_shapes), TTGlyphPen(None)
        inter_shapes[inter_g].draw(flat)
        flat.replay(pen)
        glyf[sawit_g] = pen.glyph()
        hmtx[sawit_g] = inter["hmtx"][inter_g]

    # 2. Identify base -> .gov and base -> .flag mappings from GSUB.
    gsub = font["GSUB"].table
    to_gov = gsub.LookupList.Lookup[0].SubTable[0].mapping
    flag_map = gsub.LookupList.Lookup[1].SubTable[0].mapping
    flag_by_base = {base: flag_map[base] for base in to_gov}

    # 3. Rebuild ground bars, palm rows, .gov, .flag composites, and COLR layers for new widths.
    palm_name = find_palm_glyph(font, font["COLR"].ColorLayers)
    new_glyphs = {}
    new_colr = {}
    known = set(glyf.keys())

    for base, gov in to_gov.items():
        flag = flag_by_base[base]
        width = hmtx[base][0]
        ground_name = f"tanah.w{width}"
        row_name = f"kebun.w{width}"

        if row_name not in new_glyphs:
            new_glyphs[ground_name] = (ground_glyph(width, upm), width)
            known.add(ground_name)
            parts = [(ground_name, 0), *((palm_name, x) for x in palm_positions(width, upm))]
            new_glyphs[row_name] = (composite(parts, known), width)
            known.add(row_name)

        shape = [base] if glyf[base].numberOfContours else []
        glyf[gov] = composite([(n, 0) for n in shape], known)
        glyf[flag] = composite([(n, 0) for n in (*shape, row_name)], known)
        new_colr[flag] = [(row_name, 0)] + [(n, TEXT_COLOR) for n in shape]

    order = font.getGlyphOrder() + list(new_glyphs)
    font.setGlyphOrder(order)
    glyf.setGlyphOrder(order)
    for name, (glyph, _) in new_glyphs.items():
        glyf.glyphs[name] = glyph

    for name, (glyph, width) in new_glyphs.items():
        glyph.recalcBounds(glyf)
        hmtx[name] = (width, getattr(glyph, "xMin", 0))

    for base, gov in to_gov.items():
        width = hmtx[base][0]
        for twin in (gov, flag_by_base[base]):
            glyf[twin].recalcBounds(glyf)
            hmtx[twin] = (width, getattr(glyf[twin], "xMin", 0))

    font["COLR"] = buildCOLR(new_colr, version=0)

    # 4. Update kerning from the target Inter style (extended to .flag glyphs).
    _remap_and_extend_gpos(inter, sawit_cmap, flag_by_base, font)

    # 5. Map non-breaking spaces (U+00A0) to regular space so rich-text editors match phrases.
    for table in font["cmap"].tables:
        if 0x20 in table.cmap and 0xA0 in table.cmap:
            table.cmap[0xA0] = table.cmap[0x20]

    # 6. Drop old unused Regular-width ground/row glyphs and strip hinting/glyph names.
    options = subset.Options(
        layout_features=["calt", "kern"],
        hinting=False,
        glyph_names=False,
        notdef_outline=True,
        name_IDs=["*"],
    )
    s = subset.Subsetter(options)
    s.populate(unicodes=list(sawit_cmap.keys()))
    s.subset(font)

    # 7. Sync weight/style metadata and ensure winDescent never clips palm underlines.
    for table, field in (
        ("OS/2", "usWeightClass"),
        ("OS/2", "fsSelection"),
        ("head", "macStyle"),
    ):
        setattr(font[table], field, getattr(inter[table], field))

    lowest = min(
        font["glyf"][g].yMin
        for g in font["COLR"].ColorLayers
        if hasattr(font["glyf"][g], "yMin")
    )
    font["OS/2"].usWinDescent = max(font["OS/2"].usWinDescent, -lowest)

    update_name_table(font, inter)

    # Keep GID 1 as an empty .null glyph: Chrome/DirectWrite COLR v0 on Windows
    # paints GID 1 on top of color glyphs when GID 1 contains visible contours
    # (which happens in upstream SawitSans.ttf where subsetting shifted 'A' to GID 1).
    for tag in list(font.keys()):
        _ = font[tag]
    for g in list(font.getGlyphOrder()):
        _ = font["glyf"][g]
    order = font.getGlyphOrder()
    if len(order) > 1 and font["glyf"][order[1]].numberOfContours != 0:
        null_name = ".null"
        order.insert(1, null_name)
        font.setGlyphOrder(order)
        font["glyf"].setGlyphOrder(order)
        font["glyf"][null_name] = TTGlyphPen(None).glyph()
        font["hmtx"][null_name] = (0, 0)

    font["post"].formatType = 3.0
    font.flavor = "woff2"
    font.save(out_path)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(
            "Usage: python tools/make_styles.py <SawitSans.ttf> <Inter-Style.ttf> <out.woff2>"
        )
    build_style(*sys.argv[1:])
