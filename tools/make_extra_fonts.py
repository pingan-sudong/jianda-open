# -*- coding: utf-8 -*-
"""生成「荟萃」两字的补字 TTF（衬线 / 黑体各一份），供合并进四套 PDF 字库。"""
import os, sys
from fontTools.ttLib import TTFont, TTCollection
from fontTools import subset
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jianda.make_font import cff_to_glyf

ART = os.path.dirname(os.path.abspath(__file__))
CHARS = "荟萃"


def load_sc(path):
    col = TTCollection(path, lazy=False)
    for f in col.fonts:
        nm = f["name"].getDebugName(4) or ""
        if "SC" in nm and "Mono" not in nm:
            return f
    raise SystemExit("SC font not found: " + path)


def build(src_ttc, out):
    opts = subset.Options()
    opts.name_IDs = ["*"]
    opts.name_legacy = True
    opts.name_languages = ["*"]
    opts.notdef_outline = True
    opts.recalc_bounds = True
    opts.drop_tables += ["DSIG", "GPOS", "GSUB", "BASE", "vhea", "vmtx", "VDMX"]
    opts.layout_features = []
    opts.hinting = False
    opts.glyph_names = False
    opts.legacy_kern = False
    opts.prune_unicode_ranges = False

    tmp = os.path.join(ART, "_extra_src.otf")
    load_sc(src_ttc).save(tmp)
    font = subset.load_font(tmp, opts)
    sub = subset.Subsetter(options=opts)
    sub.populate(text=CHARS)
    sub.subset(font)
    cff_to_glyf(font)
    subset.save_font(font, out, opts)
    f = TTFont(out)
    cm = f.getBestCmap()
    assert all(ord(c) in cm for c in CHARS), (out, cm)
    assert "glyf" in f and "CFF " not in f
    print("生成", out, os.path.getsize(out), "bytes", "cmap", cm)


build("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", os.path.join(ART, "extra_serif.ttf"))
build("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", os.path.join(ART, "extra_sans.ttf"))
