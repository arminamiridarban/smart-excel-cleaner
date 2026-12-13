import csv
from views import view
from datetime import date, datetime
from io import BytesIO, StringIO
from zipfile import ZipFile

import pandas as pd
from flask import Flask, request, render_template, send_file
from openpyxl import Workbook, load_workbook

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024**2


def read_table(file):
    name = file.filename.lower()
    if name.endswith('.xlsx'):
        with ZipFile(file.stream) as archive:
            if sum(z.file_size for z in archive.infolist()) > 25000000:
                raise ValueError('Workbook too large after decompression.')
        book = load_workbook(file.stream, read_only=True, keep_links=False)
        sheet = book.worksheets[0]
        if (sheet.max_column or 0) > 100 or (sheet.max_row or 0) > 10001:
            raise ValueError('Limit exceeded. Use up to 100 columns and 10,000 rows.')
        def values():
            for row in sheet.rows:
                if any(c.data_type in ('f','e') for c in row):
                    raise ValueError('Export formulas and errors as plain values first.')
                yield [c.value if c.value is not None else '' for c in row]
        source = values()
    elif name.endswith('.csv'):
        source = csv.reader(StringIO(file.read().decode('utf-8-sig')), strict=True)
    else:
        raise ValueError('Choose an XLSX or CSV file.')
    rows = []
    for row in source:
        if not row:
            continue
        if len(row)>100 or len(rows)>10000 or len(row)*(len(rows)+1)>250000:
            raise ValueError('Limit of 100 columns, 10,000 rows or 250,000 cells exceeded.')
        if rows and len(row)!=len(rows[0]):
            raise ValueError('Each row must match the header width.')
        if any(len(str(v))>32767 for v in row):
            raise ValueError('Cell too long for Excel.')
        rows.append(row)
    if len(rows)<2:
        raise ValueError('Include headers and at least one data row.')
    headers = [str(x).strip() for x in rows.pop(0)]
    if not all(headers) or len(set(headers))!=len(headers):
        raise ValueError('Use unique, nonempty column names.')
    return headers, rows


def clean(headers, rows, options):
    counts = dict(trimmed=0, dates=0, review=0)
    order = options.get('order','auto')
    def convert(key, v):
        if isinstance(v,str) and 'trim' in options and v.strip()!=v:
            counts['trimmed']+=1
            v=v.strip()
        if 'dates' not in options or 'date' not in key.lower().replace('_',' ').replace('-',' ').split() or v=='':
            return v
        if isinstance(v,datetime) and v.time()!=datetime.min.time():
            counts['review']+=1
            return v
        result = v.strftime('%Y-%m-%d') if isinstance(v,date) else None
        if isinstance(v,str):
            formats=['%Y-%m-%d','%Y/%m/%d','%d %b %Y','%b %d, %Y']
            if order!='mdy':
                formats+=['%d/%m/%Y','%d-%m-%Y']
            if order!='dmy':
                formats+=['%m/%d/%Y','%m-%d-%Y']
            possible=set()
            for fmt in formats:
                try:
                    possible.add(datetime.strptime(v,fmt).date().isoformat())
                except ValueError:
                    pass
            if len(possible)==1:
                result=possible.pop()
        if result is None:
            counts['review']+=1
            return v
        counts['dates']+=int(v!=result)
        return result
    data=[[convert(k,v) for k,v in zip(headers,row)] for row in rows]
    dup=pd.DataFrame(data,dtype=object).duplicated().tolist() if 'dedup' in options else [False]*len(data)
    kept=[r for r,d in zip(data,dup) if not d]
    counts.update(total=len(rows), retained=len(kept), removed=sum(dup),
                  missing=sum(v=='' for r in kept for v in r))
    return data,dup,kept,counts


def workbook(tables):
    book=Workbook()
    book.remove(book.active)
    for name,rows in tables:
        sheet=book.create_sheet(name)
        for row in rows:
            sheet.append(row)
        for row in sheet:
            for cell in row:
                if isinstance(cell.value,str):
                    cell.data_type='s'
        sheet.freeze_panes='A2'
        sheet.auto_filter.ref=sheet.dimensions
        for col in sheet.columns:
            sheet.column_dimensions[col[0].column_letter].width=min(45,max(len(str(c.value)) for c in col)+5)
    stream=BytesIO()
    book.save(stream)
    stream.seek(0)
    return stream


@app.get('/')
def home():
    return render_template('index.html')


@app.post('/process')
def process():
    try:
        headers, rows=read_table(request.files['file'])
        data,dup,kept,stats=clean(headers,rows,request.form)
        if 'download' in request.form:
            report=[['Metric','Count'],*stats.items(),['Removed source records (header = 1)','']]
            report += [[i+2,'Duplicate'] for i,d in enumerate(dup) if d]
            report += [['Missing values by column','Count']]+[[h,sum(r[i]=='' for r in kept)] for i,h in enumerate(headers)]
            return send_file(workbook([('Clean data',[headers,*kept]),('Report',report)]),
                             download_name='cleaned.xlsx',as_attachment=True)
        views={key:[view(headers,table[:100],dup,stats,key=='after',i)
                    for i in range(0,min(100,len(table)),8)]
               for key,table in [('before',rows),('after',kept)]}
        return dict(views=views,headers=headers,before=[[str(v) for v in r] for r in rows[:100]],
                    after=[[str(v) for v in r] for r in kept[:100]], duplicate=dup[:100],stats=stats)
    except Exception as e:
        return {'error':str(e) if type(e)==ValueError else 'Cannot read this file. Check the format and UTF-8 encoding.'},400


if __name__=='__main__':
    app.run('127.0.0.1',5055)
