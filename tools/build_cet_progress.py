#!/usr/bin/env python3
"""Build the optional native Sheets report for the CET-4 practice sampler."""
import argparse
import csv
import json
from pathlib import Path

from build_requests import ROOT, repeat, value, write


TITLE = 'CET4_Progress'
GROUPS = {
    '日常沟通': 'W049 W064 W070 W082 W083 W084 W088 W089',
    '出行安排': 'W094 W096 W113 W115 W122 W124 W139 W151',
    '学习与表达': 'W126 W128 W131 W132 W134 W136 W146 W148',
}


def build(sheet_id):
    with (ROOT / 'curriculum/starter.csv').open(encoding='utf-8', newline='') as source:
        curriculum = {row['item_id']: row for row in csv.DictReader(source)}
    words = []
    for group, item_ids in GROUPS.items():
        for item_id in item_ids.split():
            item = curriculum[item_id]
            if item['type'] != 'word':
                raise ValueError(f'Expected a vocabulary item: {item_id}')
            words.append([item_id, item['term'], item['meaning_zh'], group])
    start = 8
    end = start + len(words) - 1
    attempts = f'E{start}:E{end}'
    receptive = f'F{start}:F{end}'
    productive = f'G{start}:G{end}'
    mastery = f'I{start}:I{end}'
    log_id = 'Practice_Log!$D$2:$D$3001'
    log_valid = 'Practice_Log!$J$2:$J$3001'
    log_skill = 'Practice_Log!$E$2:$E$3001'
    log_result = 'Practice_Log!$F$2:$F$3001'
    requests = [{'addSheet': {'properties': {
        'sheetId': sheet_id, 'title': TITLE,
        'gridProperties': {'rowCount': end, 'columnCount': 9},
    }}}]
    requests.append(write(sheet_id, 0, 0, [['CET-4 词汇练习样本（自选）']]))
    requests.append(write(sheet_id, 1, 0, [[
        '练习覆盖', '样本词数', '已练词', '理解答对', '独立用对', '待复练（尚未答对）', '已掌握',
    ]]))
    requests.append(write(sheet_id, 2, 0, [[
        '=IFERROR(C3/B3,0)', f'=COUNTA(A{start}:A{end})',
        f'=COUNTIF({attempts},">0")', f'=COUNTIF({receptive},">0")',
        f'=COUNTIF({productive},">0")',
        f'=COUNTIFS({attempts},">0",{receptive},0,{productive},0)',
        f'=COUNTIF({mastery},"已掌握")',
    ]], formulas=True))
    requests.append(write(sheet_id, 4, 0, [[
        '分母为样本。理解与表达可重叠。已掌握沿用 Lingo 的跨日复测标准。',
    ]]))
    requests.append(write(sheet_id, 6, 0, [[
        '词条 ID', '词汇', '释义', '主题', '有效记录', '理解正确次数',
        '独立用对次数', '最近练习（UTC）', '进度',
    ]]))
    requests.append(write(sheet_id, start - 1, 0, words))
    key = f'$A{start}'
    filters = f'{log_id},{key},{log_valid},1'
    formulas = [
        f'=COUNTIFS({filters})',
        f'=COUNTIFS({filters},{log_skill},"receptive",{log_result},"correct")',
        f'=COUNTIFS({filters},{log_skill},"productive",{log_result},"correct")',
        f'=IF(E{start}=0,"",MAXIFS(Practice_Log!$C$2:$C$3001,{filters}))',
        f'=IF(IFNA(VLOOKUP({key},Knowledge!$A$2:$M$301,13,FALSE),"")="mastered","已掌握",'
        f'IF(G{start}>0,"独立用对",IF(F{start}>0,"理解答对",IF(E{start}>0,"待复练","未练"))))',
    ]
    for col, formula in enumerate(formulas, start=4):
        requests.append(repeat(sheet_id, start - 1, end, col, col + 1,
                               {'userEnteredValue': value(formula, True)}, 'userEnteredValue'))
    for row in (0, 1, 6):
        requests.append(repeat(sheet_id, row, row + 1, 0, 9, {
            'userEnteredFormat': {
                'backgroundColor': {'red': .89, 'green': .94, 'blue': .94},
                'textFormat': {'bold': True}, 'wrapStrategy': 'WRAP',
            },
        }, 'userEnteredFormat'))
    for row in (0, 4):
        requests.append({'mergeCells': {'range': {
            'sheetId': sheet_id, 'startRowIndex': row, 'endRowIndex': row + 1,
            'startColumnIndex': 0, 'endColumnIndex': 9,
        }, 'mergeType': 'MERGE_ALL'}})
    for r0, r1, col, kind, pattern in [
        (2, 3, 0, 'PERCENT', '0%'),
        (start - 1, end, 7, 'DATE_TIME', 'yyyy-mm-dd hh:mm'),
    ]:
        requests.append(repeat(sheet_id, r0, r1, col, col + 1, {
            'userEnteredFormat': {'numberFormat': {'type': kind, 'pattern': pattern}},
        }, 'userEnteredFormat.numberFormat'))
    for col, width in enumerate((108, 112, 140, 120, 115, 175, 124, 167, 104)):
        requests.append({'updateDimensionProperties': {
            'range': {'sheetId': sheet_id, 'dimension': 'COLUMNS',
                      'startIndex': col, 'endIndex': col + 1},
            'properties': {'pixelSize': width}, 'fields': 'pixelSize',
        }})
    requests.append({'setBasicFilter': {'filter': {'range': {
        'sheetId': sheet_id, 'startRowIndex': 6, 'endRowIndex': end,
        'startColumnIndex': 0, 'endColumnIndex': 9,
    }}}})
    return {'requests': requests, 'includeSpreadsheetInResponse': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sheet-id', type=int, required=True, help='Unused nonnegative sheet ID')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.sheet_id < 0:
        parser.error('--sheet-id must be nonnegative')
    args.output.write_text(json.dumps(build(args.sheet_id), ensure_ascii=False) + '\n',
                           encoding='utf-8')
