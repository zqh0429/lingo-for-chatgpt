import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_learning_views import EVENTS, ITEMS, build, enable_shared, book_navigation


class DataModelTest(unittest.TestCase):
    def test_book_membership_is_scoped(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript((ROOT / "tools/catalog.sql").read_text())
            db.execute("INSERT INTO catalog_sources VALUES ('s','u','r','h','l')")
            for lang, book in [('en', 'cet4-ecdict'), ('en', 'travel'), ('de', 'travel')]:
                db.execute("INSERT INTO wordbooks VALUES (?,?, 'book','selection','s')", (lang, book))
            db.execute("INSERT INTO entries VALUES ('en','gift','gift',NULL,'礼物','s','',NULL,NULL)")
            for book in ['travel', 'cet4-ecdict']:
                db.execute("INSERT INTO wordbook_entries VALUES ('en',?,'gift')", (book,))
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO wordbook_entries VALUES ('de','travel','gift')")
            self.assertEqual(db.execute("SELECT word FROM words").fetchall(), [('gift',)])
            self.assertEqual(dict(db.execute("SELECT * FROM metadata"))["word_count"], '1')

    def test_english_wordbook_and_sampler_are_separate_resources(self):
        props = {name: {"sheetId": index} for index, name in enumerate((
            "Learning_Home", "All_Items", "All_Events", "CET4_Wordbook", "CET4_Progress"))}
        batch = book_navigation(props)
        catalog = next(r["updateCells"]["rows"] for r in batch if "updateCells" in r)
        def resource(row):
            return tuple(cell["userEnteredValue"].get("stringValue") for cell in row["values"][:3])
        self.assertEqual([resource(row) for row in catalog[1:]],
                         [("en", "cet4-ecdict", "词书"), ("en", "cet4-sampler", "练习集")])
        props["Wordbook_Index"] = {"sheetId": 999}
        with self.assertRaises(ValueError):
            book_navigation(props)

    def test_shared_inputs_repeat_install(self):
        meta = {"sheets": [{"properties": {"title": title, "sheetId": i,
                 "gridProperties": {"rowCount": 10}}} for i, title in enumerate(("Knowledge", "Practice_Log"))]}
        anchors = {}
        def apply(requests):
            for r in requests:
                if 'addSheet' in r:
                    meta['sheets'].append(r['addSheet'])
                if 'appendDimension' in r:
                    d = r['appendDimension']
                    p = next(s['properties'] for s in meta['sheets'] if s['properties']['sheetId'] == d['sheetId'])
                    p['gridProperties']['rowCount'] += d['length']
                if 'updateCells' in r:
                    u = r['updateCells']
                    name = next(s['properties']['title'] for s in meta['sheets']
                                if s['properties']['sheetId'] == u['start']['sheetId'])
                    if name in ('All_Items', 'All_Events'):
                        anchors[name] = u['rows'][-1]['values'][0]['userEnteredValue']['formulaValue']
        apply(build(meta)['requests'])
        apply(enable_shared(meta, anchors)['requests'])
        anchors.update(Items_Input=ITEMS, Events_Input=EVENTS)
        self.assertEqual(enable_shared(meta, anchors)['requests'], [])
        anchors['All_Items'] = '=1'
        with self.assertRaises(ValueError):
            enable_shared(meta, anchors)
