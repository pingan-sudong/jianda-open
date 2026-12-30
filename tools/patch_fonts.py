# -*- coding: utf-8 -*-
"""给四套 PDF 字库子集补齐「荟萃」二字（法答网原子集缺字，导致 PDF 标题静默漏字）。

补字风格与原子集一致：仿宋/宋体/楷体用 Noto Serif CJK SC（衬线），黑体用 Noto Sans CJK SC。
"""
import base64, io, re, os
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options
from fontTools.merge import Merger

ART = "/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dab-245a994b6000"
EXTRA = {
    "fangsong": os.path.join(ART, "extra_serif.ttf"),
    "songti": os.path.join(ART, "extra_serif.ttf"),
    "kaiti": os.path.join(ART, "extra_serif.ttf"),
    "heiti": os.path.join(ART, "extra_sans.ttf"),
}
FILES = [
    "/workspace/检答网APP/web/index.html",
    "/workspace/检答网APP/apk_src/www/index.html",
]


def main():
    opt = Options()
    opt.layout_features = []
    opt.drop_tables += ["GSUB", "GPOS", "GDEF", "kern"]

    for path in FILES:
        s = open(path, encoding="utf-8").read()
        for name, extra_path in EXTRA.items():
            pat = r'(<script type="text/plain" id="__lib_font_%s">)(.*?)(</script>)' % name
            m = re.search(pat, s, re.S)
            assert m, (path, name)
            raw = base64.b64decode(m.group(2))
            f = TTFont(io.BytesIO(raw))
            cm = f.getBestCmap()
            if all(ord(c) in cm for c in "荟萃"):
                continue
            extra = TTFont(extra_path)
            sub = Subsetter(options=opt)
            sub.populate(text="荟萃")
            sub.subset(extra)
            extra.save("/tmp/jd_extra.ttf")
            open("/tmp/jd_base.ttf", "wb").write(raw)
            merged = Merger().merge(["/tmp/jd_base.ttf", "/tmp/jd_extra.ttf"])
            mcm = merged.getBestCmap()
            assert all(ord(c) in mcm for c in "荟萃"), name
            buf = io.BytesIO()
            merged.save(buf)
            new_b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            assert "</script" not in new_b64.lower()
            s = s[:m.start(2)] + new_b64 + s[m.end(2):]
            print(path, name, "补齐荟萃", len(raw), "→", len(buf.getvalue()))
            for vb in (
                "/workspace/检答网APP/web/vendor/font_%s.b64" % name,
                "/workspace/检答网APP/apk_src/www/vendor/font_%s.b64" % name,
                "/workspace/检答网APP/apk_src/android/app/src/main/assets/public/vendor/font_%s.b64" % name,
            ):
                if os.path.exists(vb):
                    open(vb, "w", encoding="utf-8").write(new_b64)
        open(path, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    main()
