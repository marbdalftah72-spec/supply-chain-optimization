"""Persistence: JSON document store + SQLite store (stdlib)."""
from __future__ import annotations
import json, os, sqlite3
from .exceptions import PersistenceError

class JsonStore:
    def __init__(self, path): self.path=path
    def save(self, data):
        try:
            d=os.path.dirname(os.path.abspath(self.path)); os.makedirs(d,exist_ok=True)
            tmp=self.path+".tmp"
            with open(tmp,"w",encoding="utf-8") as f: json.dump(data,f,indent=2,sort_keys=True)
            os.replace(tmp,self.path)
        except OSError as e: raise PersistenceError(str(e)) from e
    def load(self, default=None):
        if not os.path.exists(self.path): return {} if default is None else default
        try:
            with open(self.path,encoding="utf-8") as f: return json.load(f)
        except (OSError,json.JSONDecodeError) as e: raise PersistenceError(str(e)) from e
    def exists(self): return os.path.exists(self.path)

class SqliteStore:
    """Key/value + entity tables in a local SQLite file (or :memory:)."""
    def __init__(self, path=":memory:"):
        self.conn=sqlite3.connect(path); self.conn.row_factory=sqlite3.Row
        self.conn.execute("CREATE TABLE IF NOT EXISTS entities (kind TEXT, id TEXT, payload TEXT, PRIMARY KEY(kind,id))")
        self.conn.commit()
    def put(self, kind, entity_id, payload):
        self.conn.execute("INSERT OR REPLACE INTO entities VALUES (?,?,?)",(kind,str(entity_id),json.dumps(payload)))
        self.conn.commit()
    def get(self, kind, entity_id):
        row=self.conn.execute("SELECT payload FROM entities WHERE kind=? AND id=?",(kind,str(entity_id))).fetchone()
        return json.loads(row["payload"]) if row else None
    def list_kind(self, kind):
        rows=self.conn.execute("SELECT id,payload FROM entities WHERE kind=? ORDER BY id",(kind,)).fetchall()
        return [{"id":r["id"],**json.loads(r["payload"])} if isinstance(json.loads(r["payload"]),dict) else {"id":r["id"],"value":json.loads(r["payload"])} for r in rows]
    def delete(self, kind, entity_id):
        cur=self.conn.execute("DELETE FROM entities WHERE kind=? AND id=?",(kind,str(entity_id))); self.conn.commit()
        return cur.rowcount>0
    def count(self, kind=None):
        if kind: return self.conn.execute("SELECT COUNT(*) c FROM entities WHERE kind=?",(kind,)).fetchone()["c"]
        return self.conn.execute("SELECT COUNT(*) c FROM entities").fetchone()["c"]
    def close(self): self.conn.close()
