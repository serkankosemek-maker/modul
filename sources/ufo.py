"""Python kaynaklarından düzenlenebilir UFO kaynakları üretir: python ufo.py  →  sources/ufo/*.ufo

Google Fonts, fontları kendi altyapısında (fontmake / gftools builder) yeniden derler; bunun için bir font düzenleyicisinin
açabildiği kaynak ister (.ufo, .designspace, .glyphs). Bu betik derleme betiğini olduğu gibi çalıştırır ve kaydedilen her
TTF'yi, derlemede kullanılan OpenType özellik metniyle (features.fea) birlikte bir UFO'ya aktarır:
  - konturlar TrueType (quadratic) noktalarıyla, UFO yönünde (dış kontur saat yönünün tersine)
  - genişlikler, Unicode değerleri, glif sırası, font bilgileri (ad tablosu, OS/2, hhea, post, gasp)
  - kern, mark, mkmk, ccmp, calt, locl, tnum, zero ve GDEF: features.fea içinde, derlemedekiyle birebir aynı
UFO'lar Python kaynaklarıyla aynı fontu verir; ikisinden biri değişirse UFO'lar bu betikle yeniden üretilir.
Kullanım: python ufo.py [çıktı klasörü]   (fontlar da yeniden yazılır; varsayılan ../fonts)"""
import os, sys, runpy, shutil, datetime

if os.environ.get('PYTHONHASHSEED') != '0':          # derleme betiğiyle aynı, bayt bayt aynı sonuç için
    os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)

import fontTools.feaLib.builder as feabuilder
from fontTools.ttLib import TTFont
from fontTools.pens.pointPen import ReverseContourPointPen
import ufoLib2

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = 'build_pro.py'   # projenin derleme betiği
UFO_DIR = os.path.join(HERE, 'ufo')
_fea = {}

_orig_add = feabuilder.addOpenTypeFeaturesFromString
def _add(font, features, *a, **k):
    _fea[id(font)] = _fea.get(id(font), '') + features
    return _orig_add(font, features, *a, **k)
feabuilder.addOpenTypeFeaturesFromString = _add

_orig_save = TTFont.save
def _save(self, file, *a, **k):
    r = _orig_save(self, file, *a, **k)
    if isinstance(file, str) and file.endswith('.ttf') and self.flavor is None:
        to_ufo(self, _fea.get(id(self), ''), file)
    return r
TTFont.save = _save


def _nm(f, i):
    n = f['name'].getName(i, 3, 1, 0x409)
    return n.toUnicode() if n else None


def to_ufo(f, fea, ttf_path):
    ps = _nm(f, 6) or os.path.basename(ttf_path)[:-4]
    path = os.path.join(UFO_DIR, ps.replace('[', '').replace(']', '') + '.ufo')
    u = ufoLib2.Font()
    order = f.getGlyphOrder()
    cmap = {}
    for cp, g in f.getBestCmap().items(): cmap.setdefault(g, []).append(cp)
    glyf, hmtx = f['glyf'], f['hmtx']
    for name in order:
        g = u.newGlyph(name)
        g.width = hmtx[name][0]
        g.unicodes = sorted(cmap.get(name, []))
        glyf[name].drawPoints(ReverseContourPointPen(g.getPointPen()), glyf)
    u.lib['public.glyphOrder'] = order
    u.lib['public.postscriptNames'] = {n: n for n in order}
    i, os2, hhea, head, post = u.info, f['OS/2'], f['hhea'], f['head'], f['post']
    fam16, sub17 = _nm(f, 16), _nm(f, 17)
    i.familyName = fam16 or _nm(f, 1); i.styleName = sub17 or _nm(f, 2)
    i.styleMapFamilyName = _nm(f, 1); i.styleMapStyleName = _nm(f, 2).lower()
    if fam16: i.openTypeNamePreferredFamilyName = fam16; i.openTypeNamePreferredSubfamilyName = sub17
    i.copyright = _nm(f, 0); i.openTypeNameUniqueID = _nm(f, 3); i.openTypeNameVersion = _nm(f, 5)
    i.postscriptFontName = ps; i.openTypeNameManufacturer = _nm(f, 8); i.openTypeNameDesigner = _nm(f, 9)
    i.openTypeNameDescription = _nm(f, 10); i.openTypeNameManufacturerURL = _nm(f, 11); i.openTypeNameDesignerURL = _nm(f, 12)
    i.openTypeNameLicense = _nm(f, 13); i.openTypeNameLicenseURL = _nm(f, 14)
    rev = round(head.fontRevision, 3); i.versionMajor = int(rev); i.versionMinor = round((rev - int(rev)) * 1000)
    i.unitsPerEm = head.unitsPerEm
    i.openTypeHeadCreated = (datetime.datetime(1904, 1, 1) + datetime.timedelta(seconds=head.created)).strftime('%Y/%m/%d %H:%M:%S')
    i.ascender, i.descender = os2.sTypoAscender, os2.sTypoDescender
    i.xHeight, i.capHeight = os2.sxHeight, os2.sCapHeight
    i.openTypeHheaAscender, i.openTypeHheaDescender, i.openTypeHheaLineGap = hhea.ascent, hhea.descent, hhea.lineGap
    i.openTypeOS2TypoAscender, i.openTypeOS2TypoDescender, i.openTypeOS2TypoLineGap = os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = os2.usWinAscent, os2.usWinDescent
    i.openTypeOS2VendorID = os2.achVendID; i.openTypeOS2WeightClass = os2.usWeightClass; i.openTypeOS2WidthClass = os2.usWidthClass
    i.openTypeOS2Type = [b for b in range(16) if os2.fsType >> b & 1]
    i.openTypeOS2Selection = [b for b in (7, 8, 9) if os2.fsSelection >> b & 1]
    p = os2.panose
    keys = ['bFamilyType', 'bSerifStyle', 'bWeight', 'bProportion', 'bContrast', 'bStrokeVariation', 'bArmStyle',
            'bLetterForm', 'bMidline', 'bXHeight']
    i.openTypeOS2Panose = [p[k] if isinstance(p, dict) else getattr(p, k) for k in keys]
    i.postscriptUnderlinePosition, i.postscriptUnderlineThickness = post.underlinePosition, post.underlineThickness
    i.postscriptIsFixedPitch = bool(post.isFixedPitch)
    if 'gasp' in f:
        i.openTypeGaspRangeRecords = [{'rangeMaxPPEM': k, 'rangeGaspBehavior': [b for b in range(4) if v >> b & 1]}
                                      for k, v in sorted(f['gasp'].gaspRange.items())]
    u.features.text = '# Derleme betiğinin ürettiği OpenType özellikleri (sources/*.py); UFO ile birlikte yeniden üretilir.\n' + fea
    if os.path.exists(path): shutil.rmtree(path)
    os.makedirs(UFO_DIR, exist_ok=True)
    u.save(path)
    print('UFO', os.path.relpath(path, HERE))


if __name__ == '__main__':
    script = os.path.join(HERE, BUILD)
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'fonts')
    os.chdir(HERE); sys.path.insert(0, HERE)
    sys.argv = [script, out]
    runpy.run_path(script, run_name='__main__')
