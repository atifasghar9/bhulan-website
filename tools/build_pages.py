"""Build the industry landing pages and sitemap from public/index.html.

Run after every change to public/index.html:  python3 tools/build_pages.py
Each page is a copy of the home page with its own title, description and URL;
the page opens straight on that industry (see data-ind and route() in index.html).
"""
import pathlib, datetime, re

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'public'
SITE = 'https://bhulanerp.com'
PAGES = [
    ('poultry', 'poultry-farm-software', 'Poultry Farm Management Software in Pakistan | Bhulan ERP',
     'Run broiler and layer farms in one system: flocks, FCR, mortality, feed, vaccines, egg production, bird and egg sales and cost per batch. Built for poultry farms in Pakistan.'),
    ('schools', 'school-management-system', 'School Management System in Pakistan | Bhulan ERP',
     'Student attendance with biometric devices, exams and results, fee collection, timetable, transport, staff and teacher payroll in one school management system for Pakistan.'),
    ('construction', 'construction-software', 'Construction Management Software in Pakistan | Bhulan ERP',
     'Site attendance by biometric or phone, labour housing, materials, project costs and payroll with EOBI for contractors and builders in Pakistan.'),
    ('retail', 'pos-software', 'POS and Inventory Software for Shops in Pakistan | Bhulan ERP',
     'Scan barcodes and QR codes with your phone camera to sell, receive and count stock. POS, inventory, sales tax invoices and staff for shops and stores in Pakistan.'),
    ('manufacturing', 'manufacturing-erp', 'Textile and Manufacturing ERP in Pakistan | Bhulan ERP',
     'Biometric shift attendance, payroll, raw materials, finished goods and the cost of each production line, for textile mills and factories in Pakistan.'),
    ('hospitality', 'hotel-restaurant-software', 'Hotel and Restaurant Management Software in Pakistan | Bhulan ERP',
     'Split shifts, attendance, payroll, kitchen and housekeeping stores, staff housing and health cards for hotels, restaurants and catering in Pakistan.'),
    ('facilities', 'manpower-software', 'Manpower and Facilities Management Software in Pakistan | Bhulan ERP',
     'Guards, cleaners and maintenance staff at client sites: QR or phone check-in, hours per client, client invoices and payroll with EOBI, for service companies in Pakistan.'),
]

def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;')

home = (ROOT / 'index.html').read_text()
assert '<!--HEAD-->' in home and '<!--LD-->' in home
today = datetime.date.today().isoformat()
urls = [SITE + '/']
for key, slug, title, desc in PAGES:
    url = f'{SITE}/{slug}/'
    head = (f'<!--HEAD-->\n<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
            f'<meta property="og:title" content="{esc(title)}">\n<meta property="og:description" content="{esc(desc)}">\n<!--/HEAD-->')
    name = title.split(' | ')[0]
    ld = ('<!--LD-->\n<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
          f'{{"@type":"ListItem","position":1,"name":"Bhulan ERP","item":"{SITE}/"}},'
          f'{{"@type":"ListItem","position":2,"name":"{name}","item":"{url}"}}]}}</script>\n<!--/LD-->')
    page = re.sub(r'<!--HEAD-->.*?<!--/HEAD-->', lambda m: head, home, flags=re.S)
    page = re.sub(r'<!--LD-->.*?<!--/LD-->', lambda m: ld, page, flags=re.S)
    page = page.replace('<html lang="en">', f'<html lang="en" data-ind="{key}">', 1)
    assert f'data-ind="{key}"' in page
    out = ROOT / slug / 'index.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    urls.append(url)

(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('built', len(PAGES), 'pages + sitemap')
