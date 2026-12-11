"""Build every page of the site from public/index.html (the English home page).

Run after every change to public/index.html:  python3 tools/build_pages.py
Writes:
  public/<slug>/index.html        English industry pages
  public/ur/index.html            Urdu home page (right-to-left)
  public/ur/<slug>/index.html     Urdu industry pages
  public/sitemap.xml              all pages, with English/Urdu alternates
Urdu text lives in tools/ur_text.py. The phone and dashboard mock-ups stay in English,
like the real app.
"""
import pathlib, datetime, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ur_text import UR, SNIPPETS

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'public'
SITE = 'https://bhulanerp.com'
PAGES = [  # key, slug, EN title, EN description, UR title, UR description
    ('poultry', 'poultry-farm-software', 'Poultry Farm Management Software in Pakistan | Bhulan ERP',
     'Run broiler and layer farms in one system: flocks, FCR, mortality, feed, vaccines, egg production, bird and egg sales and cost per batch. Built for poultry farms in Pakistan.',
     'پولٹری فارم مینجمنٹ سافٹ ویئر پاکستان | Bhulan ERP',
     'برائلر اور لیئر فارمز ایک سسٹم میں: فلاک، FCR، اموات، فیڈ، ویکسین، انڈوں کی پیداوار، مرغی اور انڈوں کی فروخت اور فی بیچ لاگت۔ پاکستان کے پولٹری فارمز کے لیے۔'),
    ('schools', 'school-management-system', 'School Management System in Pakistan | Bhulan ERP',
     'Student attendance with biometric devices, exams and results, fee collection, timetable, transport, staff and teacher payroll in one school management system for Pakistan.',
     'اسکول مینجمنٹ سسٹم پاکستان | Bhulan ERP',
     'بائیو میٹرک حاضری، امتحانات اور نتائج، فیس، ٹائم ٹیبل، ٹرانسپورٹ، عملہ اور اساتذہ کا پے رول، پاکستان کے اسکولوں کے لیے ایک مکمل سسٹم میں۔'),
    ('construction', 'construction-software', 'Construction Management Software in Pakistan | Bhulan ERP',
     'Site attendance by biometric or phone, labour housing, materials, project costs and payroll with EOBI for contractors and builders in Pakistan.',
     'کنسٹرکشن مینجمنٹ سافٹ ویئر پاکستان | Bhulan ERP',
     'بائیو میٹرک یا فون سے سائٹ حاضری، لیبر رہائش، میٹریل، پراجیکٹ کی لاگت اور EOBI کے ساتھ پے رول، پاکستان کے ٹھیکیداروں اور بلڈرز کے لیے۔'),
    ('retail', 'pos-software', 'POS and Inventory Software for Shops in Pakistan | Bhulan ERP',
     'Scan barcodes and QR codes with your phone camera to sell, receive and count stock. POS, inventory, sales tax invoices and staff for shops and stores in Pakistan.',
     'دکانوں کے لیے POS اور انوینٹری سافٹ ویئر پاکستان | Bhulan ERP',
     'فون کے کیمرے سے بارکوڈ اور QR اسکین کر کے فروخت کریں اور اسٹاک گنیں۔ POS، انوینٹری، سیلز ٹیکس انوائس اور عملہ، پاکستان کی دکانوں کے لیے۔'),
    ('manufacturing', 'manufacturing-erp', 'Textile and Manufacturing ERP in Pakistan | Bhulan ERP',
     'Biometric shift attendance, payroll, raw materials, finished goods and the cost of each production line, for textile mills and factories in Pakistan.',
     'ٹیکسٹائل اور مینوفیکچرنگ ERP پاکستان | Bhulan ERP',
     'شفٹ کی بائیو میٹرک حاضری، پے رول، خام مال، تیار مال اور ہر پروڈکشن لائن کی لاگت، پاکستان کی ٹیکسٹائل ملز اور فیکٹریوں کے لیے۔'),
    ('hospitality', 'hotel-restaurant-software', 'Hotel and Restaurant Management Software in Pakistan | Bhulan ERP',
     'Split shifts, attendance, payroll, kitchen and housekeeping stores, staff housing and health cards for hotels, restaurants and catering in Pakistan.',
     'ہوٹل اور ریسٹورنٹ مینجمنٹ سافٹ ویئر پاکستان | Bhulan ERP',
     'اسپلٹ شفٹیں، حاضری، پے رول، کچن اور ہاؤس کیپنگ اسٹورز، اسٹاف ہاؤسنگ اور ہیلتھ کارڈز، پاکستان کے ہوٹلز اور ریسٹورنٹس کے لیے۔'),
    ('facilities', 'manpower-software', 'Manpower and Facilities Management Software in Pakistan | Bhulan ERP',
     'Guards, cleaners and maintenance staff at client sites: QR or phone check-in, hours per client, client invoices and payroll with EOBI, for service companies in Pakistan.',
     'مین پاور اور فیسلٹیز مینجمنٹ سافٹ ویئر پاکستان | Bhulan ERP',
     'کلائنٹ سائٹس پر گارڈز، صفائی اور مینٹیننس کا عملہ: QR یا فون چیک اِن، ہر کلائنٹ کے گھنٹے، انوائس اور EOBI کے ساتھ پے رول۔'),
]
UR_HOME = ('Bhulan ERP | پاکستان کے لیے HR، پے رول اور ERP سافٹ ویئر',
           'پاکستان کے لیے HR، پے رول، حاضری، انوینٹری، سیلز اور اکاؤنٹس سافٹ ویئر، FBR ٹیکس، EOBI اور موبائل ایپ کے ساتھ۔ پولٹری فارمز، اسکولوں، کنسٹرکشن اور دکانوں کے لیے تیار۔')

UR_CSS = '''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;600;700&display=swap">
<style>
/* Urdu: right-to-left, Nastaliq. Mock-ups stay English and left-to-right. */
html[dir=rtl] body{font-family:Inter,"Noto Nastaliq Urdu",serif;line-height:2.15}
html[dir=rtl] h1,html[dir=rtl] h2,html[dir=rtl] h3,html[dir=rtl] h4{font-family:Montserrat,"Noto Nastaliq Urdu",serif;letter-spacing:0;line-height:1.95;font-weight:700}
html[dir=rtl] h2{font-size:clamp(24px,2.7vw,34px)}
html[dir=rtl] .hero h1{font-size:clamp(30px,3.5vw,46px);letter-spacing:0}
html[dir=rtl] .isec h2,html[dir=rtl] .ihero h1{font-size:clamp(24px,2.6vw,34px)}
html[dir=rtl] .btn,html[dir=rtl] .links a,html[dir=rtl] .kick,html[dir=rtl] .strip a,html[dir=rtl] .inav a,html[dir=rtl] .apps a,html[dir=rtl] input,html[dir=rtl] select,html[dir=rtl] textarea,html[dir=rtl] summary{font-family:Inter,"Noto Nastaliq Urdu",sans-serif}
html[dir=rtl] .head h2{max-width:none}
html[dir=rtl] .btn{line-height:1.7;padding-top:6px;padding-bottom:6px}
html[dir=rtl] .stats b,html[dir=rtl] .hkpi b,html[dir=rtl] .mark span{font-family:Montserrat,Inter,sans-serif}
html[dir=rtl] .win,html[dir=rtl] .phone,html[dir=rtl] .hen,html[dir=rtl] .stage{direction:ltr;font-family:Inter,Arial,sans-serif;line-height:1.5}
html[dir=rtl] .win h5,html[dir=rtl] .phone b{font-family:Inter,Arial,sans-serif}
html[dir=rtl] .lnk .ic,html[dir=rtl] .back .ic{transform:scaleX(-1)}
html[dir=rtl] .stats div{border-left:0;border-right:1px solid #22394C}html[dir=rtl] .stats div:first-child{border-right:0}
@media(max-width:960px){html[dir=rtl] .stats div:nth-child(3){border-right:0}}
html[dir=rtl] .fl{animation-direction:reverse}
html[dir=rtl] .wm{right:auto;left:-30px;transform:scaleX(-1)}
html[dir=rtl] input[type=email],html[dir=rtl] input[type=tel]{direction:ltr;text-align:right}
html[dir=rtl] .frow>b{letter-spacing:0;text-transform:none;font-size:15px}
html[dir=rtl] .scrib{bottom:-.05em}
html[dir=rtl] .lang{font-family:Inter,sans-serif}
</style>'''

def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;')

def set_head(html, title, desc, url, alt_en, alt_ur):
    head = (f'<!--HEAD-->\n<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            f'<link rel="canonical" href="{url}">\n'
            f'<link rel="alternate" hreflang="en" href="{alt_en}">\n<link rel="alternate" hreflang="ur" href="{alt_ur}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{alt_en}">\n'
            f'<meta property="og:url" content="{url}">\n'
            f'<meta property="og:title" content="{esc(title)}">\n<meta property="og:description" content="{esc(desc)}">\n<!--/HEAD-->')
    return re.sub(r'<!--HEAD-->.*?<!--/HEAD-->', lambda m: head, html, count=1, flags=re.S)

def crumbs(html, name, url, home):
    ld = ('<!--LD-->\n<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
          f'{{"@type":"ListItem","position":1,"name":"Bhulan ERP","item":"{home}"}},'
          f'{{"@type":"ListItem","position":2,"name":"{name}","item":"{url}"}}]}}</script>\n<!--/LD-->')
    return re.sub(r'<!--LD-->.*?<!--/LD-->', lambda m: ld, html, count=1, flags=re.S)

def set_lang_link(html, href, ur):
    new = (f'<a class="lang" href="{href}" hreflang="en" lang="en">English</a>' if ur
           else f'<a class="lang" href="{href}" hreflang="ur" lang="ur">اردو</a>')
    out, n = re.subn(r'<a class="lang" href="[^"]*" hreflang="\w+" lang="\w+">[^<]*</a>', new, html, count=1)
    assert n == 1
    return out

# ---------- Urdu translation of the home page ----------
PROTECT = [  # mock-ups that stay English, like the real app
    r'<div class="win hw">.*?<div class="phone" id="heroPhone">',
    r'<div class="win hen".*?<div id="hsteps">',
    r"\$\('side'\)\.innerHTML.*?\$\('homePhone'\)",
    r'm:`[^`]*`',
    r"\$\('pl'\)\.innerHTML=[^\n]*",
    r"app:\{s:'.*?\{big:'[^']*'\}\]\}",
    r"const body=`[^`]*`",
    r"const phone=p=>[^\n]*",
]

def to_urdu(html):
    i = html.index('<body')
    head, body = html[:i], html[i:]
    keep = []
    def stash(m):
        keep.append(m.group(0)); return f'\x00{len(keep)-1}\x00'
    for pat in PROTECT:
        body, n = re.subn(pat, stash, body, flags=re.S)
        assert n, pat
    for a, b in SNIPPETS:
        assert a in body, a
        body = body.replace(a, b)
    missing = []
    for en in sorted(UR, key=len, reverse=True):
        pat = r'(?<=[>\'"`])(\s*)' + re.escape(en) + r'(\s*)(?=[<\'"`])'
        body, n = re.subn(pat, lambda m: m.group(1) + UR[en] + m.group(2), body)
        if not n: missing.append(en)
    if missing: print('WARNING, not found on page:', missing)
    body = re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], body)
    # links stay inside /ur/
    body = body.replace('href="/#', 'href="/ur/#').replace("'/#'+", "'/ur/#'+").replace('href="/${SL[d.k]}/"', 'href="/ur/${SL[d.k]}/"')
    for _, slug, *_r in PAGES:
        body = body.replace(f'href="/{slug}/"', f'href="/ur/{slug}/"')
    body = body.replace('href="/tools/', 'href="/ur/tools/').replace('href="/home-automation/"', 'href="/ur/home-automation/"')
    head = head.replace('<html lang="en">', '<html lang="ur" dir="rtl">', 1)
    head = head.replace('<meta property="og:locale" content="en_PK">', '<meta property="og:locale" content="ur_PK">\n<meta property="og:locale:alternate" content="en_PK">')
    head = head.replace('</head>', UR_CSS + '\n</head>', 1)
    assert 'dir="rtl"' in head
    return head + body

def leftovers(html):
    """English words left in Urdu page text (outside mock-ups), for review."""
    b = html[html.index('<body'):]
    for pat in PROTECT: b = re.sub(pat, '', b, flags=re.S)
    b = re.sub(r'<svg.*?</svg>|<style.*?</style>', '', b, flags=re.S)
    found = set(re.findall(r'>\s*([^<>{}\n]*[A-Za-z]{3,}[^<>{}\n]*?)\s*<', b))
    ok = {'Bhulan', 'ERP', 'Bhulan ERP', 'Bhulan Home', 'hello@bhulanerp.com', 'English', 'app.bhulanerp.com'}
    return sorted(x for x in found if x not in ok and not re.fullmatch(r'[\W\d]*', x))

# ---------- build ----------
home = (ROOT / 'index.html').read_text()
assert '<!--HEAD-->' in home and '<!--LD-->' in home
home = set_head(home, re.search(r'<title>(.*?)</title>', home).group(1),
                re.search(r'<meta name="description" content="(.*?)">', home).group(1),
                SITE + '/', SITE + '/', SITE + '/ur/')
(ROOT / 'index.html').write_text(home)

ur_home = to_urdu(home)
ur_home = set_head(ur_home, *UR_HOME, SITE + '/ur/', SITE + '/', SITE + '/ur/')
ur_home = set_lang_link(ur_home, '/', True)
(ROOT / 'ur').mkdir(exist_ok=True)
(ROOT / 'ur' / 'index.html').write_text(ur_home)
left = leftovers(ur_home)
if left: print('English left on Urdu page:', left)

pairs = [(SITE + '/', SITE + '/ur/')]
for key, slug, t_en, d_en, t_ur, d_ur in PAGES:
    en_url, ur_url = f'{SITE}/{slug}/', f'{SITE}/ur/{slug}/'
    for lang, base, title, desc, url, out in [('en', home, t_en, d_en, en_url, ROOT / slug),
                                              ('ur', ur_home, t_ur, d_ur, ur_url, ROOT / 'ur' / slug)]:
        page = set_head(base, title, desc, url, en_url, ur_url)
        page = crumbs(page, title.split(' | ')[0], url, SITE + ('/ur/' if lang == 'ur' else '/'))
        page = set_lang_link(page, f'/{slug}/' if lang == 'ur' else f'/ur/{slug}/', lang == 'ur')
        page = re.sub(r'<html lang="(\w+)"', lambda m: f'<html lang="{m.group(1)}" data-ind="{key}"', page, count=1)
        assert f'data-ind="{key}"' in page
        out.mkdir(exist_ok=True)
        (out / 'index.html').write_text(page)
    pairs.append((en_url, ur_url))

# Bhulan Home page: the home page with only the Bhulan Home section and the contact form showing
HOME_AUTO = ('Smart Home Automation in Pakistan | Bhulan Home',
             'Control lights, AC, cameras and locks from your phone. Solar, UPS and load-shedding status, and gas, smoke and water leak alerts, for homes, farmhouses and staff housing in Pakistan.',
             'اسمارٹ ہوم آٹومیشن پاکستان | Bhulan Home',
             'لائٹس، AC، کیمرے اور تالے اپنے فون سے کنٹرول کریں۔ سولر، UPS اور لوڈ شیڈنگ کی صورتحال، اور گیس، دھوئیں اور پانی کے رساؤ کے الرٹ، گھروں، فارم ہاؤسز اور اسٹاف ہاؤسنگ کے لیے۔')
en_url, ur_url = f'{SITE}/home-automation/', f'{SITE}/ur/home-automation/'
for lang, base, title, desc, url, out in [('en', home, *HOME_AUTO[:2], en_url, ROOT / 'home-automation'),
                                          ('ur', ur_home, *HOME_AUTO[2:], ur_url, ROOT / 'ur' / 'home-automation')]:
    page = set_head(base, title, desc, url, en_url, ur_url)
    page = crumbs(page, 'Bhulan Home', url, SITE + ('/ur/' if lang == 'ur' else '/'))
    page = set_lang_link(page, '/home-automation/' if lang == 'ur' else '/ur/home-automation/', lang == 'ur')
    page = re.sub(r'<html lang="(\w+)"', lambda m: f'<html lang="{m.group(1)}" data-page="home"', page, count=1)
    # buttons inside the section stay on this page
    pre = '/ur/' if lang == 'ur' else '/'
    i = page.index('id="home-auto"'); j = page.index('</section>', page.index('class="huse"'))
    page = page[:i] + page[i:j].replace(f'href="{pre}#contact"', 'href="#contact"').replace(f'href="{pre}#hsteps"', 'href="#hsteps"') + page[j:]
    assert 'data-page="home"' in page
    out.mkdir(exist_ok=True)
    (out / 'index.html').write_text(page)
pairs.append((en_url, ur_url))

# free calculators (English + Urdu), privacy and terms (English): tools/build_extra.py
import build_extra
extra_pairs, extra_single = build_extra.build(ROOT, SITE, set_head, crumbs, set_lang_link, esc)
pairs += extra_pairs

today = datetime.date.today().isoformat()
def entry(loc, en, ur):
    return (f'  <url><loc>{loc}</loc><lastmod>{today}</lastmod>'
            f'<xhtml:link rel="alternate" hreflang="en" href="{en}"/>'
            f'<xhtml:link rel="alternate" hreflang="ur" href="{ur}"/>'
            f'<xhtml:link rel="alternate" hreflang="x-default" href="{en}"/></url>\n')
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + ''.join(entry(en, en, ur) + entry(ur, en, ur) for en, ur in pairs)
    + ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in extra_single) + '</urlset>\n')
print('built', 2 * len(PAGES) + 2, 'home and industry pages,', 2 * len(extra_pairs) + len(extra_single), 'extra pages + sitemap,', 2 * len(pairs) + len(extra_single), 'URLs')
