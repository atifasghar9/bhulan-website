"""Extra pages that are not copies of the home page: free calculators, privacy policy, terms.

Called by build_pages.py after the home and industry pages are built, so the header, footer,
icons and styles always match the home page. Do not run it on its own.
Calculators are in English and Urdu; privacy and terms are English only.

Rates used (update every July after the budget):
  Salary tax: salaried slabs for tax year 2027 (1 Jul 2026 to 30 Jun 2027), Finance Act 2026.
  EOBI: minimum wage Rs 40,700, employer 5% (Rs 2,035), employee 1% (Rs 407), circular 01/2026-27.
"""
import re, json

UPDATED = '11 December 2026'

PAGE_CSS = '''<style>
.xp h1{font-size:clamp(30px,3.6vw,46px);font-weight:800;margin:4px 0 12px}
.xp .lead{color:var(--soft);font-size:18px;max-width:760px}
.xp .back{display:inline-flex;align-items:center;gap:6px;font-weight:600;text-decoration:none;margin-bottom:18px}
.calc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;margin-top:28px;align-items:start}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:clamp(20px,3vw,28px)}
.calc label{display:block;font-weight:600;font-size:14px;margin:16px 0 6px}.calc label:first-child{margin-top:0}
.calc label small{color:var(--soft);font-weight:400}
.calc input{width:100%;font:600 18px Inter,Arial,sans-serif;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);direction:ltr}
.calc input:focus{outline:2px solid var(--acc);outline-offset:1px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:10px;overflow:hidden;margin-top:10px}
.seg button{font:600 14px Inter,"Noto Nastaliq Urdu",sans-serif;padding:9px 16px;border:0;background:transparent;color:var(--ink);cursor:pointer}
.seg button.on{background:var(--btn);color:var(--btnt)}
.res{background:#0B2033;color:#EAF1EE;border-radius:16px;padding:clamp(20px,3vw,28px)}
.res .big small{color:#A9BAC0;font-size:14px}
.res .big b{display:block;font:800 clamp(32px,4vw,46px) Montserrat,Inter,sans-serif;color:#3EC4A0;direction:ltr;unicode-bidi:isolate;margin-top:4px}
.res dl{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px 16px;margin:20px 0 0;padding-top:18px;border-top:1px solid #22394C}
.res dt{color:#A9BAC0}.res dd{margin:0;font-weight:700;direction:ltr;unicode-bidi:isolate}
.tbl{width:100%;border-collapse:collapse;font-size:15px}
.tbl th,.tbl td{padding:10px 8px;border-bottom:1px solid var(--line);text-align:start}
.tbl th{font-size:13px;color:var(--soft);font-weight:600}
.tbl td:first-child{direction:ltr;unicode-bidi:isolate}html[dir=rtl] .tbl td{text-align:right}
.tbl tr.on td{background:var(--mint);font-weight:700}
.note{color:var(--soft);font-size:14px;margin-top:16px}
.xp h2{font-size:clamp(22px,2.4vw,28px);margin:40px 0 14px}
.xp .prose{max-width:780px}.xp .prose p,.xp .prose li{color:var(--soft);margin-top:10px}
.xp .prose h2{font-size:22px;margin:34px 0 4px}.xp .prose ul{padding-inline-start:22px;margin:8px 0 0}
.xp .prose strong{color:var(--ink)}
.tcards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:28px}
.tcards a{display:block;text-decoration:none;color:var(--ink);transition:transform .2s ease,box-shadow .2s ease}
.tcards a:hover{transform:translateY(-3px);box-shadow:0 18px 40px -24px #0B203366}
.tcards h3{margin:16px 0 8px}.tcards p{color:var(--soft);font-size:15px}.tcards .go{display:inline-flex;gap:6px;align-items:center;color:var(--acc);font-weight:600;margin-top:14px}
html[dir=rtl] .tcards .go .ic,html[dir=rtl] .xp .back .ic{transform:scaleX(-1)}
@media(max-width:860px){.calc,.tcards{grid-template-columns:minmax(0,1fr)}}
</style>'''

# ---------- text ----------
T = {
 'en': dict(
  tools='Free tools', back='All free tools', demo='Try the live demo', book='Book a demo',
  cta_h='Let Bhulan do this every month', home_lbl='Bhulan ERP',
  # hub
  hub_t='Free Business Calculators for Pakistan | Bhulan ERP',
  hub_d='Free salary tax, EOBI and broiler FCR calculators for Pakistan, updated for 2026-27. No sign-up.',
  hub_k='Free tools', hub_h='Free calculators for Pakistani businesses',
  hub_p='Quick answers for payroll and farms, updated for 2026-27. No sign-up, and nothing you type leaves your phone or computer.',
  open='Open calculator',
  # tax
  tax_t='Salary Tax Calculator Pakistan 2026-27 | Bhulan ERP',
  tax_d='Work out income tax on your salary for tax year 2027 (July 2026 to June 2027) with the latest FBR salaried slabs. Monthly tax, yearly tax and take-home pay.',
  tax_n='Salary tax calculator', tax_k='Tax year 2027', tax_h='Salary tax calculator Pakistan 2026-27',
  tax_p='Income tax on a salary for tax year 2027 (1 July 2026 to 30 June 2027), using the salaried slabs in the Finance Act 2026.',
  tax_card='Income tax on salary, monthly and yearly, with take-home pay.',
  sal='Your salary (Rs)', per_m='Per month', per_y='Per year',
  r_mtax='Tax per month', r_ytax='Tax per year', r_take='Take-home per month', r_inc='Income per year', r_eff='Share of income paid as tax',
  slabs='Salaried tax slabs, tax year 2027', th_inc='Yearly taxable income (Rs)', th_tax='Tax',
  upto='Up to', above='Above', nil='No tax', plus=lambda fx, r, a: (f'Rs {fx:,} + ' if fx else '') + f'{r}% of the amount above Rs {a:,}',
  tax_note='This is an estimate for salaried people. Tax-free allowances, tax credits (for example on donations or pension funds) and other income can change your real tax. Check with FBR or a tax adviser before filing.',
  tax_cta='Bhulan payroll deducts the right tax from every salary each month and keeps yearly records for tax certificates.',
  # eobi
  eobi_t='EOBI Contribution Calculator 2026-27 | Bhulan ERP',
  eobi_d='EOBI contribution for 2026-27: employer 5% (Rs 2,035) and employee 1% (Rs 407) per person per month on the Rs 40,700 minimum wage. Work out your total.',
  eobi_n='EOBI calculator', eobi_k='Rates from 1 July 2026', eobi_h='EOBI contribution calculator 2026-27',
  eobi_p='See what your business and your employees pay to EOBI, at the rates in force from 1 July 2026.',
  eobi_card='Employer and employee EOBI shares for your whole team.',
  emps='Insured employees', months='Months',
  r_tot='Total to deposit per month', r_er='Employer share (5%), not deducted from pay', r_ee='Employee share (1%), deducted from pay', r_per='Total for', r_months='months',
  rates='Rates used', rt=[('Minimum wage used', 'Rs 40,700 a month'), ('Employer share, 5%', 'Rs 2,035 per person'), ('Employee share, 1%', 'Rs 407 per person'), ('Total per person', 'Rs 2,442 a month'), ('Due date', 'By the 15th of the next month')],
  eobi_note='EOBI is worked out on the minimum wage, not on each person\'s actual salary. Rates are from EOBI circular 01/2026-27. EOBI generally applies to businesses with 5 or more employees. Check eobi.gov.pk for any later change.',
  eobi_cta='Bhulan payroll adds EOBI to every payslip and totals what you owe each month.',
  # fcr
  fcr_t='Broiler FCR Calculator: Feed Conversion, Mortality and EPEF | Bhulan ERP',
  fcr_d='Free broiler FCR calculator for poultry farms in Pakistan. Work out feed conversion ratio, mortality, EPEF and feed cost per kg of chicken.',
  fcr_n='Broiler FCR calculator', fcr_k='Poultry', fcr_h='Broiler FCR calculator',
  fcr_p='Work out feed conversion ratio, mortality, EPEF and feed cost for a broiler flock in seconds.',
  fcr_card='Feed conversion, mortality, EPEF and feed cost per kg.',
  placed='Chicks placed', alive='Birds alive (sold or in shed)', wt='Average live weight (kg)', feed='Total feed used (kg)', age='Flock age (days)', bag='Feed price per 50 kg bag (Rs)', opt='optional',
  r_fcr='FCR (feed per kg of chicken)', r_lw='Total live weight', r_mort='Mortality', r_fpb='Feed per bird', r_epef='EPEF', r_cost='Feed cost per kg of chicken',
  how='How it is worked out',
  fcr_how=['<strong>FCR</strong> = total feed ÷ total live weight. Lower is better: less feed for each kg of chicken.',
           '<strong>Mortality</strong> = birds lost ÷ chicks placed × 100.',
           '<strong>EPEF</strong> = (livability % × average weight in kg × 100) ÷ (age in days × FCR). Higher is better. It puts growth, survival and feed use into one number, so you can compare flocks and sheds.',
           'This simple FCR uses the weight of the birds still alive. Some farms also add the weight of dead birds to get an adjusted FCR.'],
  fcr_cta='Bhulan works out FCR, mortality and cost per batch from your daily farm entries, shed by shed.',
 ),
 'ur': dict(
  tools='مفت حساب کتاب', back='تمام مفت حساب کتاب', demo='لائیو ڈیمو آزمائیں', book='ڈیمو بُک کریں',
  cta_h='یہ حساب Bhulan ہر مہینے خود کرے', home_lbl='Bhulan ERP',
  hub_t='پاکستانی کاروبار کے لیے مفت کیلکولیٹر | Bhulan ERP',
  hub_d='تنخواہ پر ٹیکس، EOBI اور برائلر FCR کے مفت کیلکولیٹر، 2026-27 کے مطابق۔ کوئی سائن اپ نہیں۔',
  hub_k='مفت حساب کتاب', hub_h='پاکستانی کاروبار کے لیے مفت کیلکولیٹر',
  hub_p='پے رول اور فارم کے فوری حساب، 2026-27 کے مطابق۔ کوئی سائن اپ نہیں، اور جو آپ لکھتے ہیں وہ آپ کے فون یا کمپیوٹر سے باہر نہیں جاتا۔',
  open='کیلکولیٹر کھولیں',
  tax_t='تنخواہ پر ٹیکس کیلکولیٹر پاکستان 2026-27 | Bhulan ERP',
  tax_d='ٹیکس سال 2027 (جولائی 2026 سے جون 2027) کے نئے FBR سلیبز سے اپنی تنخواہ پر ٹیکس معلوم کریں: ماہانہ ٹیکس، سالانہ ٹیکس اور ہاتھ میں آنے والی تنخواہ۔',
  tax_n='تنخواہ ٹیکس کیلکولیٹر', tax_k='ٹیکس سال 2027', tax_h='تنخواہ پر ٹیکس کیلکولیٹر پاکستان 2026-27',
  tax_p='ٹیکس سال 2027 (1 جولائی 2026 سے 30 جون 2027) میں تنخواہ پر انکم ٹیکس، فنانس ایکٹ 2026 کے تنخواہ دار سلیبز کے مطابق۔',
  tax_card='تنخواہ پر ماہانہ اور سالانہ ٹیکس، اور ہاتھ میں آنے والی تنخواہ۔',
  sal='آپ کی تنخواہ (روپے)', per_m='ماہانہ', per_y='سالانہ',
  r_mtax='ماہانہ ٹیکس', r_ytax='سالانہ ٹیکس', r_take='ماہانہ ہاتھ میں تنخواہ', r_inc='سالانہ آمدن', r_eff='آمدن کا کتنا حصہ ٹیکس',
  slabs='تنخواہ دار افراد کے ٹیکس سلیبز، ٹیکس سال 2027', th_inc='سالانہ قابلِ ٹیکس آمدن (روپے)', th_tax='ٹیکس',
  upto='تک', above='سے زیادہ', nil='کوئی ٹیکس نہیں', plus=lambda fx, r, a: (f'{fx:,} روپے + ' if fx else '') + f'{a:,} روپے سے اوپر رقم کا {r}%',
  tax_note='یہ تنخواہ دار افراد کے لیے اندازہ ہے۔ ٹیکس سے مستثنیٰ الاؤنسز، ٹیکس کریڈٹ (مثلاً عطیات یا پنشن فنڈ پر) اور دوسری آمدن سے اصل ٹیکس بدل سکتا ہے۔ ریٹرن فائل کرنے سے پہلے FBR یا ٹیکس ایڈوائزر سے تصدیق کر لیں۔',
  tax_cta='Bhulan پے رول ہر مہینے ہر تنخواہ سے درست ٹیکس کاٹتا ہے اور ٹیکس سرٹیفکیٹ کے لیے سالانہ ریکارڈ رکھتا ہے۔',
  eobi_t='EOBI حصہ کیلکولیٹر 2026-27 | Bhulan ERP',
  eobi_d='2026-27 کے لیے EOBI: آجر 5% (2,035 روپے) اور ملازم 1% (407 روپے) فی کس ماہانہ، 40,700 روپے کم از کم اجرت پر۔ اپنا کل حساب کریں۔',
  eobi_n='EOBI کیلکولیٹر', eobi_k='1 جولائی 2026 سے نافذ ریٹس', eobi_h='EOBI حصہ کیلکولیٹر 2026-27',
  eobi_p='دیکھیں آپ کا کاروبار اور آپ کے ملازمین EOBI کو کتنا جمع کرواتے ہیں، 1 جولائی 2026 سے نافذ ریٹس کے مطابق۔',
  eobi_card='پوری ٹیم کے لیے آجر اور ملازم کا EOBI حصہ۔',
  emps='رجسٹرڈ ملازمین', months='مہینے',
  r_tot='ماہانہ کل جمع کروانا ہے', r_er='آجر کا حصہ (5%)، تنخواہ سے نہیں کٹتا', r_ee='ملازم کا حصہ (1%)، تنخواہ سے کٹتا ہے', r_per='کل برائے', r_months='مہینے',
  rates='استعمال شدہ ریٹس', rt=[('کم از کم اجرت', 'Rs 40,700 ماہانہ'), ('آجر کا حصہ، 5%', 'Rs 2,035 فی کس'), ('ملازم کا حصہ، 1%', 'Rs 407 فی کس'), ('فی کس کل', 'Rs 2,442 ماہانہ'), ('آخری تاریخ', 'اگلے مہینے کی 15 تاریخ تک')],
  eobi_note='EOBI کم از کم اجرت پر لگتا ہے، ہر شخص کی اصل تنخواہ پر نہیں۔ ریٹس EOBI سرکلر 01/2026-27 سے لیے گئے ہیں۔ عام طور پر EOBI ان کاروباروں پر لاگو ہوتا ہے جہاں 5 یا زیادہ ملازمین ہوں۔ بعد کی کسی تبدیلی کے لیے eobi.gov.pk دیکھ لیں۔',
  eobi_cta='Bhulan پے رول ہر تنخواہ کی پرچی میں EOBI شامل کرتا ہے اور ہر مہینے کی کل رقم بتاتا ہے۔',
  fcr_t='برائلر FCR کیلکولیٹر: فیڈ کنورژن، اموات اور EPEF | Bhulan ERP',
  fcr_d='پاکستان کے پولٹری فارمز کے لیے مفت برائلر FCR کیلکولیٹر: فیڈ کنورژن ریشو، اموات، EPEF اور فی کلو فیڈ کی لاگت۔',
  fcr_n='برائلر FCR کیلکولیٹر', fcr_k='پولٹری', fcr_h='برائلر FCR کیلکولیٹر',
  fcr_p='برائلر فلاک کا فیڈ کنورژن ریشو، اموات، EPEF اور فیڈ کی لاگت سیکنڈوں میں معلوم کریں۔',
  fcr_card='فیڈ کنورژن، اموات، EPEF اور فی کلو فیڈ کی لاگت۔',
  placed='ڈالے گئے چوزے', alive='زندہ مرغیاں (فروخت شدہ یا شیڈ میں)', wt='اوسط زندہ وزن (کلو)', feed='کل استعمال شدہ فیڈ (کلو)', age='فلاک کی عمر (دن)', bag='فیڈ کی 50 کلو بوری کی قیمت (روپے)', opt='اختیاری',
  r_fcr='FCR (فی کلو مرغی فیڈ)', r_lw='کل زندہ وزن', r_mort='اموات', r_fpb='فی مرغی فیڈ', r_epef='EPEF', r_cost='فی کلو مرغی فیڈ کی لاگت',
  how='حساب کیسے ہوتا ہے',
  fcr_how=['<strong>FCR</strong> = کل فیڈ ÷ کل زندہ وزن۔ جتنا کم ہو اتنا بہتر: ہر کلو مرغی پر کم فیڈ۔',
           '<strong>اموات</strong> = مرنے والی مرغیاں ÷ ڈالے گئے چوزے × 100۔',
           '<strong>EPEF</strong> = (زندہ رہنے کی شرح % × اوسط وزن کلو × 100) ÷ (عمر دنوں میں × FCR)۔ جتنا زیادہ ہو اتنا بہتر۔ یہ بڑھوتری، زندہ رہنے کی شرح اور فیڈ کو ایک نمبر میں لے آتا ہے تاکہ آپ فلاکس اور شیڈز کا موازنہ کر سکیں۔',
           'یہ سادہ FCR صرف زندہ مرغیوں کا وزن لیتا ہے۔ کچھ فارمز مری ہوئی مرغیوں کا وزن بھی شامل کر کے درست شدہ FCR نکالتے ہیں۔'],
  fcr_cta='Bhulan آپ کی روزانہ فارم کے اندراج سے ہر شیڈ کا FCR، اموات اور فی بیچ لاگت خود نکالتا ہے۔',
 ),
}
SLABS = [(0, 600000, 0, 0), (600000, 1200000, 0, 1), (1200000, 2200000, 6000, 11), (2200000, 3200000, 116000, 20),
         (3200000, 4100000, 316000, 25), (4100000, 5600000, 541000, 29), (5600000, 7000000, 976000, 32), (7000000, None, 1424000, 35)]
TOOLS = [('salary-tax-calculator', 'tax', 'coin'), ('eobi-calculator', 'eobi', 'shield'), ('fcr-calculator', 'fcr', 'egg')]

def I(n): return f'<svg class="ic"><use href="#i-{n}"/></svg>'

def cta(t, text):
    return (f'<section class="band"><div class="wrap"><div class="ctaband"><div><h2 style="font-size:clamp(24px,2.6vw,32px)">{t["cta_h"]}</h2><p>{text}</p></div>'
            f'<div class="cta" style="margin:0"><a class="btn p" href="https://app.bhulanerp.com/#/demo" target="_blank" rel="noopener">{t["demo"]}</a>'
            f'<a class="btn o" href="{{H}}#contact">{t["book"]}</a></div></div></div></section>')

def top(t, kick, h, p, back=True):
    b = f'<a class="back" href="{{H}}tools/">{I("left")}{t["back"]}</a><br>' if back else ''
    return f'{b}<span class="kick">{kick}</span><h1>{h}</h1><p class="lead">{p}</p>'

def hub(t):
    cards = ''.join(f'<a class="card" href="{{H}}tools/{slug}/"><span class="icb">{I(ic)}</span><h3>{t[k+"_n"]}</h3><p>{t[k+"_card"]}</p>'
                    f'<span class="go">{t["open"]} {I("arrow")}</span></a>' for slug, k, ic in TOOLS)
    return f'<main class="band xp"><div class="wrap">{top(t, t["hub_k"], t["hub_h"], t["hub_p"], False)}<div class="tcards">{cards}</div></div></main>' + cta(t, t['tax_cta'])

def tax(t, lang):
    rows = ''
    for i, (lo, hi, fx, r) in enumerate(SLABS):
        rng = (f'0 – {hi:,}' if lo == 0 else f'{lo+1:,} – {hi:,}' if hi else f'{lo:,} +')
        tx = t['nil'] if r == 0 else t['plus'](fx, r, lo)
        rows += f'<tr data-i="{i}"><td>{rng}</td><td>{tx}</td></tr>'
    body = f'''<main class="band xp"><div class="wrap">{top(t, t["tax_k"], t["tax_h"], t["tax_p"])}
<div class="calc"><div class="card"><label for="sal">{t["sal"]}</label><input id="sal" type="number" inputmode="numeric" min="0" step="1000" value="150000">
<div class="seg" role="group"><button type="button" class="on" data-p="m">{t["per_m"]}</button><button type="button" data-p="y">{t["per_y"]}</button></div>
<p class="note">{t["tax_note"]}</p></div>
<div class="res" aria-live="polite"><div class="big"><small>{t["r_mtax"]}</small><b id="mt">–</b></div><dl>
<dt>{t["r_ytax"]}</dt><dd id="yt">–</dd><dt>{t["r_take"]}</dt><dd id="tk">–</dd><dt>{t["r_inc"]}</dt><dd id="yi">–</dd><dt>{t["r_eff"]}</dt><dd id="ef">–</dd></dl></div></div>
<h2>{t["slabs"]}</h2><div class="card" style="padding:8px 16px"><table class="tbl"><thead><tr><th>{t["th_inc"]}</th><th>{t["th_tax"]}</th></tr></thead><tbody id="slabs">{rows}</tbody></table></div>
</div></main>''' + cta(t, t['tax_cta'])
    js = '''const S=%s;const R=n=>'Rs '+Math.round(n).toLocaleString('en-US');let per='m';
const calc=()=>{const v=Math.max(0,+document.getElementById('sal').value||0),y=per==='m'?v*12:v;let i=0;for(let k=S.length-1;k>=0;k--){if(y>S[k][0]){i=k;break}}
const s=S[i],tx=y>s[0]?s[2]+(y-s[0])*s[3]/100:0;
document.getElementById('mt').textContent=R(tx/12);document.getElementById('yt').textContent=R(tx);document.getElementById('tk').textContent=R((y-tx)/12);
document.getElementById('yi').textContent=R(y);document.getElementById('ef').textContent=(y?(tx/y*100).toFixed(1):'0.0')+'%%';
document.querySelectorAll('#slabs tr').forEach(r=>r.classList.toggle('on',+r.dataset.i===i))};
document.getElementById('sal').addEventListener('input',calc);
document.querySelectorAll('.seg button').forEach(b=>b.addEventListener('click',()=>{if(b.dataset.p===per)return;const el=document.getElementById('sal');el.value=Math.round(b.dataset.p==='y'?el.value*12:el.value/12);per=b.dataset.p;document.querySelectorAll('.seg button').forEach(x=>x.classList.toggle('on',x===b));calc()}));calc();''' % json.dumps(SLABS).replace('null', '1e99')
    return body, js

def eobi(t, lang):
    rt = ''.join(f'<tr><th>{a}</th><td>{b}</td></tr>' for a, b in t['rt'])
    body = f'''<main class="band xp"><div class="wrap">{top(t, t["eobi_k"], t["eobi_h"], t["eobi_p"])}
<div class="calc"><div class="card"><label for="n">{t["emps"]}</label><input id="n" type="number" inputmode="numeric" min="0" value="10">
<label for="m">{t["months"]}</label><input id="m" type="number" inputmode="numeric" min="1" max="120" value="12">
<h3 style="margin-top:24px">{t["rates"]}</h3><table class="tbl">{rt}</table></div>
<div class="res" aria-live="polite"><div class="big"><small>{t["r_tot"]}</small><b id="tot">–</b></div><dl>
<dt>{t["r_er"]}</dt><dd id="er">–</dd><dt>{t["r_ee"]}</dt><dd id="ee">–</dd><dt>{t["r_per"]} <span id="mm">12</span> {t["r_months"]}</dt><dd id="all">–</dd></dl>
<p class="note" style="color:#A9BAC0">{t["eobi_note"]}</p></div></div>
</div></main>''' + cta(t, t['eobi_cta'])
    js = '''const R=n=>'Rs '+Math.round(n).toLocaleString('en-US');
const calc=()=>{const n=Math.max(0,Math.floor(+document.getElementById('n').value||0)),m=Math.max(1,Math.floor(+document.getElementById('m').value||1));
document.getElementById('er').textContent=R(n*2035);document.getElementById('ee').textContent=R(n*407);document.getElementById('tot').textContent=R(n*2442);
document.getElementById('mm').textContent=m;document.getElementById('all').textContent=R(n*2442*m)};
['n','m'].forEach(id=>document.getElementById(id).addEventListener('input',calc));calc();'''
    return body, js

def fcr(t, lang):
    f = lambda id, lbl, v, opt=False: f'<label for="{id}">{lbl}{" <small>(" + t["opt"] + ")</small>" if opt else ""}</label><input id="{id}" type="number" inputmode="decimal" min="0" step="any" value="{v}">'
    how = ''.join(f'<p>{x}</p>' for x in t['fcr_how'])
    body = f'''<main class="band xp"><div class="wrap">{top(t, t["fcr_k"], t["fcr_h"], t["fcr_p"])}
<div class="calc"><div class="card">{f("pl", t["placed"], 10000)}{f("al", t["alive"], 9600)}{f("wt", t["wt"], 2.2)}{f("fd", t["feed"], 34000)}{f("ag", t["age"], 35)}{f("bg", t["bag"], "", True)}</div>
<div class="res" aria-live="polite"><div class="big"><small>{t["r_fcr"]}</small><b id="fcr">–</b></div><dl>
<dt>{t["r_lw"]}</dt><dd id="lw">–</dd><dt>{t["r_mort"]}</dt><dd id="mo">–</dd><dt>{t["r_fpb"]}</dt><dd id="fpb">–</dd><dt>{t["r_epef"]}</dt><dd id="ep">–</dd><dt>{t["r_cost"]}</dt><dd id="co">–</dd></dl></div></div>
<div class="prose"><h2>{t["how"]}</h2>{how}</div>
</div></main>''' + cta(t, t['fcr_cta'])
    js = '''const g=id=>Math.max(0,+document.getElementById(id).value||0),put=(id,v)=>document.getElementById(id).textContent=v,N=(n,d)=>n.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const calc=()=>{const pl=g('pl'),al=Math.min(g('al'),pl||g('al')),wt=g('wt'),fd=g('fd'),ag=g('ag'),bg=g('bg');const lw=al*wt,f=lw?fd/lw:0,liv=pl?al/pl*100:0;
put('fcr',f?N(f,2):'–');put('lw',lw?N(lw,0)+' kg':'–');put('mo',pl?N(100-liv,1)+'%':'–');put('fpb',al?N(fd/al,2)+' kg':'–');
put('ep',f&&ag?N(liv*wt*100/(ag*f),0):'–');put('co',f&&bg?'Rs '+N(f*bg/50,0):'–')};
['pl','al','wt','fd','ag','bg'].forEach(id=>document.getElementById(id).addEventListener('input',calc));calc();'''
    return body, js

PRIVACY = '''<main class="band xp"><div class="wrap prose"><span class="kick">Legal</span><h1>Privacy policy</h1><p class="lead">Last updated: {UPDATED}</p>
<p>This policy explains, in plain words, what information Bhulan ERP collects, why, and what we do with it. It covers this website (bhulanerp.com) and the Bhulan app (app.bhulanerp.com).</p>
<h2>Who we are</h2><p>Bhulan ERP makes business software for HR, payroll, attendance, stock, sales and accounts in Pakistan. You can reach us at <a href="mailto:hello@bhulanerp.com">hello@bhulanerp.com</a>.</p>
<h2>This website</h2><ul>
<li><strong>Contact form.</strong> The form does not store anything on our servers. When you press send, it opens WhatsApp or your email app with your message, and we receive what you choose to send: usually your name, phone number, type of business and team size. We use it only to reply to you and set up a demo.</li>
<li><strong>Calculators.</strong> The free calculators run inside your browser. The numbers you type are not sent to us.</li>
<li><strong>Visit statistics.</strong> We may use Cloudflare Web Analytics to count visits and see which pages are popular. It does not use cookies and does not track you across other websites.</li>
<li><strong>Fonts and hosting.</strong> The site is served by Cloudflare and loads fonts from Google Fonts. Like any web server, they see your IP address and browser type when they send you a page.</li></ul>
<h2>The Bhulan app</h2><p>Companies that use Bhulan enter information about their business, staff, students, customers and stock. This can include names, CNIC numbers, phone numbers, salaries, attendance, fees and photos.</p><ul>
<li><strong>The company owns its data.</strong> We hold and process it only to run the service for that company.</li>
<li><strong>Access.</strong> Each company's records are kept apart by database rules, and inside a company each user sees only what their role allows. Our team looks at a company's data only when the company asks for help, or when needed to keep the service running and secure.</li>
<li><strong>Where it is stored.</strong> Data is stored with Supabase on Amazon Web Services cloud servers, encrypted, and sent over secure HTTPS connections.</li>
<li><strong>Permission.</strong> A company that adds people's details (for example employees or students) is responsible for having their permission or another lawful reason to do so.</li>
<li><strong>Live demo.</strong> The demo uses sample data that stays in your own browser. Nothing you change in the demo is sent to us.</li></ul>
<h2>What we never do</h2><p>We never sell, rent or trade personal information, and we do not show adverts in Bhulan.</p>
<h2>Who else handles data</h2><p>We use a small number of service providers to run Bhulan: Cloudflare (website and app hosting), Supabase on Amazon Web Services (database and sign-in), and Google Fonts. We may also share information if the law requires it.</p>
<h2>How long we keep it</h2><p>We keep a company's data while it uses Bhulan. When a company leaves, it can export its records first, and we then delete them, unless the law requires us to keep something for longer. Messages you send us are kept only as long as needed to deal with your enquiry.</p>
<h2>Your choices</h2><p>You can ask us what information we hold about you, or ask us to correct or delete it, by writing to <a href="mailto:hello@bhulanerp.com">hello@bhulanerp.com</a>. If your details were added by your employer or school, we may ask you to contact them first, as they control that data.</p>
<h2>Changes</h2><p>If we change this policy we will update the date at the top of this page.</p>
</div></main>'''.replace('{UPDATED}', UPDATED)

TERMS = '''<main class="band xp"><div class="wrap prose"><span class="kick">Legal</span><h1>Terms of use</h1><p class="lead">Last updated: {UPDATED}</p>
<p>These terms apply when you use bhulanerp.com, the free calculators, the live demo, or the Bhulan app. By using them you agree to these terms.</p>
<h2>The website and calculators</h2><p>We work to keep the information on this site accurate and up to date, but it is general information, not legal, tax or financial advice. The calculators give estimates. Check important figures with FBR, EOBI, your bank or a qualified adviser before you rely on them.</p>
<h2>The live demo</h2><p>The demo shows sample businesses and made-up people. Any resemblance to real people is by chance. Demo data is saved only in your browser and can be reset at any time.</p>
<h2>Accounts</h2><p>Bhulan accounts are set up by us for each client company. The company is responsible for who it gives access to, for keeping passwords private, and for the information its users enter.</p>
<h2>Fair use</h2><p>Please do not use Bhulan to break the law, to store information you have no right to hold, to try to reach another company's data, or to disrupt the service for others.</p>
<h2>Fees</h2><p>Prices and payment terms are agreed in writing with each client before they start. Nothing on this website is a price offer.</p>
<h2>Your data</h2><p>Your business data stays yours. See our <a href="/privacy/">privacy policy</a> for how we look after it.</p>
<h2>Availability</h2><p>We aim to keep Bhulan running smoothly at all times, but we cannot promise it will never be interrupted, for example during maintenance or problems with internet or hosting providers.</p>
<h2>Our software and brand</h2><p>The Bhulan software, name and logo belong to Bhulan ERP. You may not copy or resell them.</p>
<h2>Liability</h2><p>To the extent the law allows, we are not responsible for indirect losses, such as lost profit, that come from using this website, the calculators or the demo.</p>
<h2>Changes and contact</h2><p>We may update these terms and will change the date at the top when we do. Questions: <a href="mailto:hello@bhulanerp.com">hello@bhulanerp.com</a>.</p>
</div></main>'''.replace('{UPDATED}', UPDATED)

PAGES = [  # path, kind, langs
    ('tools', 'hub'), ('tools/salary-tax-calculator', 'tax'), ('tools/eobi-calculator', 'eobi'), ('tools/fcr-calculator', 'fcr'),
    ('privacy', 'privacy'), ('terms', 'terms'),
]

def parts(html):
    head = html[:html.index('</head>')]
    head = re.sub(r'<!--LD-->.*?<!--/LD-->', '<!--LD--><!--/LD-->', head, flags=re.S)
    b = html.index('<body')
    defs_end = html.index('</defs></svg>', b) + len('</defs></svg>')
    pre = html[b:defs_end]
    header = re.search(r'<header class="top">.*?</header>', html, re.S).group(0)
    foot = re.search(r'<a class="waf".*?</footer>', html, re.S).group(0)
    js = html[html.index('<script>', html.index('</footer>')):]
    wa = re.search(r"const WA='(\d*)';", js).group(1)
    social = re.search(r'const SOCIAL=\{.*?\};', js).group(0)
    fitjs = re.search(r'// collapse the menu.*?\n\$\(\'menu\'\)\.addEventListener[^\n]*', js, re.S).group(0)
    return head, pre, header, foot, wa, social, fitjs

def page_js(wa, social, fitjs, extra):
    return ('<script>\n{\nconst $=id=>document.getElementById(id);\n' + fitjs + '\n'
            f"const WA='{wa}';\n"
            "if(WA){const w=$('waf');w.href='https://wa.me/'+WA+'?text='+encodeURIComponent('Assalam o Alaikum, I would like to know more about Bhulan ERP.');w.target='_blank';w.rel='noopener';w.hidden=false}\n"
            + social + "\n{const ab={Facebook:'f',LinkedIn:'in',YouTube:'yt',Instagram:'ig'},L=Object.entries(SOCIAL).filter(x=>x[1]);"
            "if(L.length){$('soc').innerHTML=L.map(([n,u])=>`<a href=\"${u}\" target=\"_blank\" rel=\"noopener\" aria-label=\"${n}\" title=\"${n}\">${ab[n]}</a>`).join('');$('soc').hidden=false}}\n"
            "$('yr').textContent=new Date().getFullYear();\n" + extra + '\n}\n</script>\n</body>\n</html>\n')

def build(ROOT, SITE, set_head, crumbs, set_lang_link, esc):
    en_html = (ROOT / 'index.html').read_text()
    ur_html = (ROOT / 'ur' / 'index.html').read_text()
    out_pairs, out_single = [], []
    for path, kind in PAGES:
        langs = ['en', 'ur'] if kind in ('hub', 'tax', 'eobi', 'fcr') else ['en']
        en_url, ur_url = f'{SITE}/{path}/', f'{SITE}/ur/{path}/'
        for lang in langs:
            t = T[lang]
            head, pre, header, foot, wa, social, fitjs = parts(ur_html if lang == 'ur' else en_html)
            H = '/ur/' if lang == 'ur' else '/'
            if kind == 'hub': body, js, title, desc, name = hub(t), '', t['hub_t'], t['hub_d'], t['hub_h']
            elif kind in ('tax', 'eobi', 'fcr'):
                body, js = {'tax': tax, 'eobi': eobi, 'fcr': fcr}[kind](t, lang)
                title, desc, name = t[kind + '_t'], t[kind + '_d'], t[kind + '_n']
            elif kind == 'privacy':
                body, js, title, name = PRIVACY, '', 'Privacy Policy | Bhulan ERP', 'Privacy policy'
                desc = 'How Bhulan ERP collects, uses and protects information on bhulanerp.com and in the Bhulan app.'
            else:
                body, js, title, name = TERMS, '', 'Terms of Use | Bhulan ERP', 'Terms of use'
                desc = 'The terms for using bhulanerp.com, the free calculators, the live demo and the Bhulan app.'
            body = body.replace('{H}', H)
            url = ur_url if lang == 'ur' else en_url
            doc = head + '\n' + PAGE_CSS + '\n</head>\n' + pre + '\n' + header + '\n' + body + '\n' + foot + '\n' + page_js(wa, social, fitjs, js)
            if len(langs) == 2:
                doc = set_head(doc, title, desc, url, en_url, ur_url)
                doc = set_lang_link(doc, f'/{path}/' if lang == 'ur' else f'/ur/{path}/', lang == 'ur')
            else:
                doc = set_head(doc, title, desc, url, en_url, en_url)
                doc = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', '', doc)
                doc = set_lang_link(doc, '/ur/', False)
            parent = ('Free tools' if lang == 'en' else T['ur']['tools'], f'{SITE}{H}tools/') if path.startswith('tools/') else None
            ld = ('<!--LD-->\n<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
                  f'{{"@type":"ListItem","position":1,"name":"Bhulan ERP","item":"{SITE}{H}"}}'
                  + (f',{{"@type":"ListItem","position":2,"name":"{parent[0]}","item":"{parent[1]}"}}' if parent else '')
                  + f',{{"@type":"ListItem","position":{3 if parent else 2},"name":"{name}","item":"{url}"}}]}}</script>\n<!--/LD-->')
            doc = re.sub(r'<!--LD-->.*?<!--/LD-->', lambda m: ld, doc, count=1, flags=re.S)
            assert doc.count('<header class="top">') == 1 and '{H}' not in doc
            out = ROOT / ('ur/' if lang == 'ur' else '') / path
            out.mkdir(parents=True, exist_ok=True)
            (out / 'index.html').write_text(doc)
        (out_pairs if len(langs) == 2 else out_single).append((en_url, ur_url) if len(langs) == 2 else en_url)
    return out_pairs, out_single
