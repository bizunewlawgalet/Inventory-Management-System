import os
import json
from threading import Lock

DATA_DIR = os.path.join(os.path.dirname(__file__), 'Fileservce')
_lock = Lock()

def _ensure():
    os.makedirs(DATA_DIR, exist_ok=True)
    for name in ('employee', 'supplier', 'category', 'product'):
        path = os.path.join(DATA_DIR, f"{name}.json")
        if not os.path.exists(path):
            with open(path, 'w', encoding='utf-8') as f:
                json.dump([], f)

def _path(table):
    _ensure()
    return os.path.join(DATA_DIR, f"{table}.json")

def get_all(table):
    path = _path(table)
    with _lock:
        with open(path, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except Exception:
                return []

def write_all(table, rows):
    path = _path(table)
    with _lock:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(rows, f, indent=2)

def find(table, key, value):
    rows = get_all(table)
    for r in rows:
        if str(r.get(key)) == str(value):
            return r
    return None

def insert(table, record, id_field=None):
    rows = get_all(table)
    # auto assign id if needed
    if id_field:
        if record.get(id_field):
            # ensure uniqueness
            if find(table, id_field, record[id_field]):
                raise ValueError('duplicate id')
        else:
            # assign next numeric id
            maxid = 0
            for r in rows:
                try:
                    v = int(r.get(id_field, 0))
                    if v > maxid:
                        maxid = v
                except Exception:
                    pass
            record[id_field] = maxid + 1
    rows.append(record)
    write_all(table, rows)
    return record

def update(table, key_field, key_value, updates: dict):
    rows = get_all(table)
    found = False
    for i, r in enumerate(rows):
        if str(r.get(key_field)) == str(key_value):
            rows[i] = {**r, **updates}
            found = True
            break
    if not found:
        raise KeyError('not found')
    write_all(table, rows)
    return rows[i]

def delete(table, key_field, key_value):
    rows = get_all(table)
    new = [r for r in rows if str(r.get(key_field)) != str(key_value)]
    if len(new) == len(rows):
        raise KeyError('not found')
    write_all(table, new)

def create_tables():
    _ensure()
