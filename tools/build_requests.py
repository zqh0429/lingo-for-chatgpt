#!/usr/bin/env python3
"""Build a Sheets batchUpdate payload offline. No credentials, no I/O to Google."""
import argparse
import csv
import json
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def value(v, formula=False):
    if isinstance(v, bool):
        return {'boolValue': v}
    if isinstance(v, (int, float)):
        return {'numberValue': v}
    if formula:
        if not isinstance(v, str) or not v.startswith('='):
            raise ValueError('expected formula')
        return {'formulaValue': v}
    return {'stringValue': str(v)}


def col_index(s):
    n = 0
    for c in s:
        n = n * 26 + ord(c) - 64
    return n - 1


def rect(sid, r0, r1, c0, c1):
    return dict(sheetId=sid, startRowIndex=r0, endRowIndex=r1,
                startColumnIndex=c0, endColumnIndex=c1)


def write(sid, r, c, rows, formulas=False):
    return {'updateCells': {'start': dict(sheetId=sid, rowIndex=r, columnIndex=c),
            'rows': [{'values': [{'userEnteredValue': value(x, formulas and isinstance(x, str) and x.startswith('='))} for x in row]} for row in rows],
            'fields': 'userEnteredValue'}}


def repeat(sid, r0, r1, c0, c1, cell, fields):
    return {'repeatCell': {'range': rect(sid,r0,r1,c0,c1), 'cell': cell, 'fields': fields}}


def build(default_sheet_id, database_id='UNSET', source_commit='UNSET'):
    if not isinstance(default_sheet_id, int) or default_sheet_id < 0:
        raise ValueError('actual default sheet ID must be a nonnegative integer')
    spec = json.loads((ROOT/'install/workbook.json').read_text())
    used = {default_sheet_id}
    ids = {'System': default_sheet_id}
    for sheet in spec['sheets'][1:]:
        sid = next(i for i in range(1001, 1100) if i not in used)
        used.add(sid); ids[sheet['name']] = sid
    req = [{'updateSpreadsheetProperties': {'properties': {'timeZone': spec['timezone'], 'autoRecalc': 'HOUR'}, 'fields': 'timeZone,autoRecalc'}}]
    for sheet in spec['sheets']:
        sid = ids[sheet['name']]
        props = dict(sheetId=sid, title=sheet['name'], gridProperties=dict(rowCount=sheet['rows'],columnCount=sheet['cols'],frozenRowCount=1))
        req.append({'updateSheetProperties': {'properties': props, 'fields': 'title,gridProperties(rowCount,columnCount,frozenRowCount)'}} if sheet['name']=='System' else {'addSheet': {'properties': props}})
    for sheet in spec['sheets']:
        sid = ids[sheet['name']]
        if 'seed' in sheet:
            rows = [list(x) for x in sheet['seed']]
            if sheet['name']=='System':
                rows[5][1] = source_commit; rows[6][1] = database_id
            req.append(write(sid,0,0,rows,formulas=sheet['name']=='Dashboard'))
        else:
            req.append(write(sid,0,0,[sheet['headers']]))
        if 'seed_csv' in sheet:
            with (ROOT/sheet['seed_csv']).open(encoding='utf-8', newline='') as f:
                raw=list(csv.reader(f))[1:]
            rows=[[a,b,c,d,int(e),int(o),g,float(h)] for a,b,c,d,e,o,g,h in raw]
            if len(rows)>sheet['rows']-1: raise ValueError('capacity exceeded')
            req.append(write(sid,1,0,rows))
        for col, formula in sheet.get('formula_fill', {}).items():
            ci=col_index(col)
            req.append(repeat(sid,1,sheet['rows'],ci,ci+1,{'userEnteredValue':value(formula,True)},'userEnteredValue'))
        for address, formula in sheet.get('seed_cells',{}).items():
            col,row=re.fullmatch(r'([A-Z]+)(\d+)',address).groups()
            req.append(write(sid,int(row)-1,col_index(col),[[formula]],formulas=True))
        req.append(repeat(sid,0,1,0,sheet['cols'],{'userEnteredFormat':{'backgroundColor':{'red':.92,'green':.92,'blue':.92},'textFormat':{'bold':True},'wrapStrategy':'WRAP'}},'userEnteredFormat'))
        for addr,fmt in sheet.get('formats',{}).items():
            c1,r1,c2,r2=re.fullmatch(r'([A-Z]+)(\d+):([A-Z]+)(\d+)',addr).groups()
            fmtobj={'type':fmt,'pattern':'yyyy-mm-dd hh:mm' if fmt=='DATE_TIME' else '0.0%'}
            req.append(repeat(sid,int(r1)-1,int(r2),col_index(c1),col_index(c2)+1,{'userEnteredFormat':{'numberFormat':fmtobj}},'userEnteredFormat.numberFormat'))
        req.append({'updateDimensionProperties':{'range':{'sheetId':sid,'dimension':'ROWS','startIndex':0,'endIndex':1},'properties':{'pixelSize':40},'fields':'pixelSize'}})
        req.append({'updateDimensionProperties':{'range':{'sheetId':sid,'dimension':'COLUMNS','startIndex':0,'endIndex':sheet['cols']},'properties':{'pixelSize':150},'fields':'pixelSize'}})
        if sheet['name']=='Practice_Log':
            req.append({'updateDimensionProperties':{'range':{'sheetId':sid,'dimension':'COLUMNS','startIndex':8,'endIndex':9},'properties':{'pixelSize':300},'fields':'pixelSize'}})
    return {'requests':req,'includeSpreadsheetInResponse':False}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--default-sheet-id',required=True,type=int)
    ap.add_argument('--database-id',default='UNSET')
    ap.add_argument('--source-commit',default='UNSET')
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    payload=build(args.default_sheet_id,args.database_id,args.source_commit)
    args.output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{len(payload["requests"])} requests written to {args.output}; not submitted')
if __name__=='__main__': main()
