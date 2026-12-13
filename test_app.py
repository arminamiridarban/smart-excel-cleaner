import unittest
from pathlib import Path
from io import BytesIO
from openpyxl import load_workbook
from app import app,workbook

def post(blob,name='data.csv',**kw):
    return app.test_client().post('/process',data=dict(file=(BytesIO(blob),name),trim='1',dates='1',dedup='1',**kw))

class Tests(unittest.TestCase):
    def test_examples(self):
        for f in ('orders.xlsx','static/orders.csv'):
            raw=Path(f).read_bytes()
            s=post(raw,f).json
            self.assertEqual(s['stats'],dict(total=128,retained=120,removed=8,missing=7,trimmed=32,dates=88,review=0))
            b=load_workbook(BytesIO(post(raw,f,download='1').data))
            self.assertEqual(b.sheetnames,['Clean data','Report'])
            self.assertEqual(b.active.max_row,121)
    def test_dates(self):
        raw=b'id,Order date\n 001,01/02/2026\n001,01/02/2026\n'
        self.assertEqual(post(raw).json['after'],[['001','01/02/2026']])
        self.assertEqual(post(raw,order='dmy').json['after'],[['001','2026-02-01']])
        self.assertEqual(post(raw,order='mdy').json['after'],[['001','2026-01-02']])
    def test_literal(self):
        raw=b'id,notes\n0002,=1+2\n0003,<script>\n'
        self.assertNotIn('<script>',post(raw).json['views']['after'][0])
        b=load_workbook(BytesIO(post(raw,download='1').data))
        self.assertEqual(b.active['B2'].data_type,'s')
        self.assertEqual(b.active['A2'].value,'0002')
    def test_errors(self):
        for blob in (b'',b'a,a\n1,2',b'a,b\n1',b'header'):
            self.assertEqual(post(blob).status_code,400)
        self.assertEqual(post(b'bad','bad.xlsx').status_code,400)
    def test_options_off(self):
        r=app.test_client().post('/process',data={'file':(BytesIO(b'id\n 1\n 1'),'demo.csv')})
        self.assertEqual(r.json['after'],[[' 1'],[' 1']])

    def test_preview_limit_does_not_truncate_export(self):
        raw = ('id\n' + ''.join(f'row-{i:03d}\n' for i in range(1,111))).encode()
        preview = post(raw).json
        for mode in ('before', 'after'):
            self.assertEqual(len(preview[mode]), 100)
            last = preview['views'][mode][-1]
            self.assertIn('row-100', last)
            self.assertNotIn('row-101', last)
        sheet = load_workbook(BytesIO(post(raw, download='1').data)).active
        self.assertEqual(sheet['A111'].value, 'row-110')
