"""Compare SSRS-rendered May PDFs to SQL totals captured by the same viewer."""
from decimal import Decimal
from pathlib import Path
import csv
import re
from pypdf import PdfReader

root = Path("data/raw")
with (root/"server-control.csv").open(encoding="utf-8-sig") as src:
    controls = list(csv.DictReader(src))
assert [r['Customer'] for r in controls] == ['0','1']
for row in controls:
    customer = row['Customer']
    doc = PdfReader(root/f'server-{customer}.pdf')
    last = doc.pages[-1].extract_text()
    numbers = last.split('Total\n')[-1].splitlines()[:3]
    assert len(numbers)==3 and 'Total\n' in last
    for field,amount in zip(['Invoices','Sales','Profit'],numbers):
        assert Decimal(amount.replace(',','')) == Decimal(row[field]), (customer,field)
    for n,page in enumerate(doc.pages,1):
        content = page.extract_text()
        assert '2016-05-01' in content and '2016-05-31' in content
        assert re.search(rf'\b{n} of {len(doc.pages)}\b',content)
    print(customer, len(doc.pages), 'pages matched', numbers)
