#!/usr/bin/env python3
"""Build optional read-only multilingual views from native Sheets metadata."""
import argparse
import json
from pathlib import Path

from build_requests import repeat, write

ITEMS = ["language", "item_id", "type", "term", "reading", "meaning_zh", "topic", "stage"]
EVENTS = ["language", "event_id", "session_id", "observed_at_utc", "item_id", "skill",
          "outcome", "kind", "evidence", "exposure_count", "source_valid", "delayed_correct"]
VIEWS = ("Learning_Home", "All_Items", "All_Events")
# Columns in each legacy writer's physical schema. None means not recorded.
ITEM_SOURCES = (
    ("Knowledge", "en", ("A", "B", "C", None, "D", None, "E")),
    ("JP_Items", "ja", ("A", "B", "C", "D", "E", "F", "G")),
)
EVENT_SOURCES = (
    ("Practice_Log", "en", ("A", "B", "@C", "D", "E", "F", "H", "I", "G", "J", "K")),
    ("JP_Practice_Log", "ja", ("A", "B", "C", "D", "E", "F", "G", "H", None, None, "I")),
)


def projection(props, sources, shared, headers):
    blocks = []
    capacity = 1
    for name, language, columns in sources:
        if name not in props:
            continue
        key = f"{name}!A2:A"
        blank = f'IF({key}<>"","","")'
        fields = [f'IF({key}<>"","{language}","")']
        for col in columns:
            if col is None:
                fields.append(blank)
            elif col.startswith("@"):
                ref = f"{name}!{col[1:]}2:{col[1:]}"
                fields.append(f'IF({key}="","",TEXT({ref},"yyyy-mm-dd")&"T"&TEXT({ref},"hh:mm:ss")&"Z")')
            else:
                fields.append(f"{name}!{col}2:{col}")
        blocks.append("HSTACK(" + ",".join(fields) + ")")
        capacity += props[name]["gridProperties"]["rowCount"] - 1
    if shared in props:
        last = chr(ord("A") + len(headers) - 1)
        blocks.append(f"{shared}!A2:{last}")
        capacity += props[shared]["gridProperties"]["rowCount"] - 1
    data = ",".join(blocks)
    formula = f'=ARRAYFORMULA(LET(records,VSTACK({data}),IFNA(FILTER(records,INDEX(records,0,2)<>""),"")))'
    return formula, capacity


def link(sheet_id, title):
    return f'=HYPERLINK("#gid={sheet_id}","{title}")'


def build(metadata):
    props = {s["properties"]["title"]: s["properties"] for s in metadata["sheets"]}
    if not {"Knowledge", "Practice_Log"}.issubset(props):
        raise ValueError("Expected the verified Lingo core workbook")
    for pair in [("JP_Items", "JP_Practice_Log"), ("Items_Input", "Events_Input")]:
        if (pair[0] in props) != (pair[1] in props):
            raise ValueError(f"Incomplete source pair: {pair}")
    if any(name in props for name in VIEWS):
        raise ValueError("Views already present: verify existing anchors before refresh")
    used = {p["sheetId"] for p in props.values()}
    available = (i for i in range(2200, 9999) if i not in used)
    ids = {name: next(available) for name in VIEWS}
    items, item_rows = projection(props, ITEM_SOURCES, "Items_Input", ITEMS)
    events, event_rows = projection(props, EVENT_SOURCES, "Events_Input", EVENTS)
    requests = []
    widths = {
        "Learning_Home": (245, 170, 440),
        "All_Items": (100, 130, 110, 235, 180, 300, 160, 120),
        "All_Events": (100, 335, 255, 190, 115, 130, 125, 150, 470, 140, 120, 145),
    }
    for name, rows in zip(VIEWS, (512, item_rows, event_rows)):
        sid = ids[name]
        props_new = {"sheetId": sid, "title": name,
                     "gridProperties": {"rowCount": rows, "columnCount": len(widths[name]),
                                        "frozenRowCount": 1}}
        if name == "Learning_Home":
            props_new["index"] = 0
        requests.append({"addSheet": {"properties": props_new}})
        for col, width in enumerate(widths[name]):
            requests.append({"updateDimensionProperties": {
                "range": {"sheetId": sid, "dimension": "COLUMNS", "startIndex": col, "endIndex": col + 1},
                "properties": {"pixelSize": width}, "fields": "pixelSize"}})
        requests.append(repeat(sid, 0, 1, 0, len(widths[name]), {"userEnteredFormat": {
            "backgroundColor": {"red": .92, "green": .94, "blue": .94},
            "textFormat": {"bold": True}}}, "userEnteredFormat"))
    for name, headers, formula in (("All_Items", ITEMS, items), ("All_Events", EVENTS, events)):
        requests.append(write(ids[name], 0, 0, [headers, [formula]], formulas=True))
    props.update({name: {"sheetId": sid} for name, sid in ids.items()})
    requests.extend(book_navigation(props))
    return {"requests": requests}


def legacy_home(props):
    ids = {name: props[name]["sheetId"] for name in VIEWS}
    home = [["学习数据库", "当前数量", "统计口径"],
            [link(ids["All_Items"], "跨语言学习项目"), '=COUNTIF(All_Items!B2:B,"?*")', "按语言与项目 ID 区分，含词汇、语法等项目"],
            [link(ids["All_Events"], "跨语言练习记录"), '=COUNTIF(All_Events!B2:B,"?*")', "已写入的原始事件，包含课内复测"],
            [link(props["Practice_Log"]["sheetId"], "英语有效练习"), '=COUNTIF(Practice_Log!J2:J,1)', "按英语日志的有效性规则统计"]]
    if "JP_Practice_Log" in props:
        home.append([link(props["JP_Practice_Log"]["sheetId"], "日语练习记录"),
                     '=COUNTIF(All_Events!A2:A,"ja")', "按原始事件统计，保留即时复测"])
    for name, label in (("CET4_Progress", "CET-4 练习样本"), ("CET4_Wordbook", "CET-4 全词库")):
        if name in props:
            home.append([link(props[name]["sheetId"], label), f'={name}!C3&" / "&{name}!B3',
                         "已练词 / 本词书收录词数"])
    for name, label, note in (
        ("Daily_Queue", "英语复习队列", "按现有记忆模型排定复习"),
        ("JP_Memory", "日语记忆状态", "按学习项目与技能查看记忆状态"),
        ("System", "英语设置与档案", "安装状态、英语目标与分级"),
        ("JP_Profile", "日语档案", "日语目标与分级"),
    ):
        if name in props:
            home.append([link(props[name]["sheetId"], label), "", note])
    return home


def book_navigation(props):
    if "Wordbook_Index" in props:
        raise ValueError("Wordbook_Index already exists; preserve registered resources")
    used = {p["sheetId"] for p in props.values()}
    index_id = next(i for i in range(2200, 9999) if i not in used)
    home_id = props["Learning_Home"]["sheetId"]
    rows = [["语言代码", "资源 ID", "类型", "名称", "已练词", "收录词", "进度页 gid"]]
    for tab, resource_id, kind, title in (
        ("CET4_Wordbook", "cet4-ecdict", "词书", "CET-4（ECDICT）"),
        ("CET4_Progress", "cet4-sampler", "练习集", "CET-4 自选练习样本"),
    ):
        if tab in props:
            rows.append(["en", resource_id, kind, title, f"={tab}!C3", f"={tab}!B3",
                         props[tab]["sheetId"]])
    requests = [{"addSheet": {"properties": {"sheetId": index_id, "title": "Wordbook_Index",
                 "gridProperties": {"rowCount": 500, "columnCount": 9, "frozenRowCount": 1}}}},
                write(index_id, 0, 0, rows, formulas=True),
                write(index_id, 0, 8, [["可选语言"], [
                    '=SORT(UNIQUE(TOCOL(VSTACK("en",All_Items!A2:A,All_Events!A2:A,A2:A),1)))'
                ]], formulas=True)]
    # Keep language-local workflow links also available from the new home.
    def destination(en, ja, label):
        def target(tab):
            return link(props[tab]["sheetId"], label)[1:] if tab in props else '""'
        return f'=SWITCH($B$2,"en",{target(en)},"ja",{target(ja)},"")'

    home = [
        ["学习首页", "当前选择", "查看范围"],
        ["学习语言", "en", '=SWITCH(B2,"en","英语","ja","日语",B2)'],
        [link(props["All_Items"]["sheetId"], "本语言学习项目数"), '=COUNTIF(All_Items!A2:A,B2)', "词汇、语法等学习项目"],
        [link(props["All_Events"]["sheetId"], "本语言练习记录数"), '=COUNTIF(All_Events!A2:A,B2)', "包含整句练习与课内复测"],
        ["本语言词书数", '=COUNTIFS(Wordbook_Index!A2:A,B2,Wordbook_Index!C2:C,"词书")', "自选练习集单列"],
        [destination("System", "JP_Profile", "语言档案"), destination("Daily_Queue", "JP_Memory", "复习与记忆"),
         link(index_id, "全部语言的词书目录")],
        ["本语言的学习资源", "已练词 / 收录词", "类型"],
        ['=IFNA(MAP(FILTER(Wordbook_Index!D2:D,Wordbook_Index!A2:A=$B$2),'
         'FILTER(Wordbook_Index!G2:G,Wordbook_Index!A2:A=$B$2),'
         'LAMBDA(title,gid,IF(ISNUMBER(gid),HYPERLINK("#gid="&gid,title),title))),"暂无已登记资源")',
         '=IFNA(ARRAYFORMULA(FILTER(Wordbook_Index!E2:E&" / "&Wordbook_Index!F2:F,Wordbook_Index!A2:A=$B$2)),"")',
         '=IFNA(FILTER(Wordbook_Index!C2:C,Wordbook_Index!A2:A=$B$2),"")'],
    ]
    requests.append(write(home_id, 0, 0, home, formulas=True))
    requests.append({"setDataValidation": {"range": {"sheetId": home_id,
        "startRowIndex": 1, "endRowIndex": 2, "startColumnIndex": 1, "endColumnIndex": 2},
        "rule": {"condition": {"type": "ONE_OF_RANGE", "values": [
            {"userEnteredValue": "=Wordbook_Index!$I$2:$I"}]}, "strict": True, "showCustomUi": True}}})
    for sid, row, cols in ((index_id, 0, 9), (home_id, 6, 3)):
        requests.append(repeat(sid, row, row + 1, 0, cols, {"userEnteredFormat": {
            "backgroundColor": {"red": .92, "green": .94, "blue": .94},
            "textFormat": {"bold": True}}}, "userEnteredFormat"))
    requests.append({"updateDimensionProperties": {"range": {"sheetId": index_id,
        "dimension": "COLUMNS", "startIndex": 1, "endIndex": 4},
        "properties": {"pixelSize": 175}, "fields": "pixelSize"}})
    return requests


def upgrade_home(metadata, current):
    props = {s["properties"]["title"]: s["properties"] for s in metadata["sheets"]}
    old = legacy_home(props)
    if [[c or "" for c in row] for row in current] != old:
        raise ValueError("Existing home differs from the original layout; inspect before upgrading")
    sid = props["Learning_Home"]["sheetId"]
    clear = {"updateCells": {"range": {"sheetId": sid, "startRowIndex": 0,
             "endRowIndex": len(old), "startColumnIndex": 0, "endColumnIndex": 3},
             "fields": "userEnteredValue"}}
    requests = [clear]
    size = props["Learning_Home"]["gridProperties"]["rowCount"]
    if size < 512:
        requests.append({"appendDimension": {"sheetId": sid, "dimension": "ROWS", "length": 512 - size}})
    return {"requests": [*requests, *book_navigation(props)]}


def enable_shared(metadata, anchors):
    """Add one pair of input tables for all future languages, without touching old writers."""
    props = {s["properties"]["title"]: s["properties"] for s in metadata["sheets"]}
    used = {p["sheetId"] for p in props.values()}
    available = (i for i in range(2200, 9999) if i not in used)
    specs = [("All_Items", "Items_Input", ITEM_SOURCES, ITEMS, 301),
             ("All_Events", "Events_Input", EVENT_SOURCES, EVENTS, 3001)]
    requests = []
    for view, shared, sources, headers, rows in specs:
        expected, _ = projection(props, sources, shared, headers)
        if anchors.get(view) != expected:
            raise ValueError(f"Unexpected view formula: {view}")
        if shared in props:
            if anchors.get(shared) != headers:
                raise ValueError(f"Unexpected input headers: {shared}")
        else:
            sid = next(available)
            props[shared] = {"sheetId": sid, "title": shared, "gridProperties": {
                "rowCount": rows, "columnCount": len(headers), "frozenRowCount": 1}}
            requests.append({"addSheet": {"properties": props[shared]}})
            requests.append(write(sid, 0, 0, [headers]))
        formula, capacity = projection(props, sources, shared, headers)
        existing = props[view]["gridProperties"]["rowCount"]
        if existing < capacity:
            requests.append({"appendDimension": {"sheetId": props[view]["sheetId"],
                                                 "dimension": "ROWS", "length": capacity - existing}})
        if formula != expected:
            requests.append(write(props[view]["sheetId"], 1, 0, [[formula]], formulas=True))
    return {"requests": requests}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--upgrade-home", type=Path, metavar="ROWS",
                      help="JSON rows of literal values and formulas from the previous home")
    mode.add_argument("--enable-shared", type=Path, metavar="ANCHORS",
                        help="JSON of current view formulas and any existing shared input headers")
    args = parser.parse_args()
    metadata = json.loads(args.metadata.read_text())
    if args.upgrade_home:
        payload = upgrade_home(metadata, json.loads(args.upgrade_home.read_text()))
    elif args.enable_shared:
        payload = enable_shared(metadata, json.loads(args.enable_shared.read_text()))
    else:
        payload = build(metadata)
    args.output.write_text(json.dumps(payload, ensure_ascii=False))
