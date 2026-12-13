from test_app import post,Path
raw=Path('orders.xlsx').read_bytes()
s=post(raw,'orders.xlsx').json
for label in ('before','after'):
    Path('portfolio/'+label+'.svg').write_text(s['views'][label][0])
Path('portfolio/cleaned.xlsx').write_bytes(post(raw,'orders.xlsx',download='1').data)
