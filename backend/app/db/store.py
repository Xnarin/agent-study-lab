import hashlib
import json
import os
import secrets
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from functools import lru_cache

from alembic import command
from alembic.config import Config
from pydantic import JsonValue, TypeAdapter
from sqlalchemy import URL, create_engine, event
from sqlalchemy.pool import NullPool

codec = TypeAdapter(JsonValue)


def encode(data):
    return json.dumps(
        codec.validate_python(data),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def digest(data):
    return hashlib.sha256(encode(data).encode()).hexdigest()


def now():
    return datetime.now(UTC).isoformat(timespec="microseconds")


def uid(prefix):
    v = (time.time_ns() // 1000000 << 80) | secrets.randbits(80)
    return (
        prefix
        + "_"
        + "".join(
            "0123456789ABCDEFGHJKMNPQRSTVWXYZ"[(v >> i) & 31]
            for i in range(125, -1, -5)
        )
    )


@lru_cache
def engine(path):
    e = create_engine(URL.create("sqlite", database=path), poolclass=NullPool)

    @event.listens_for(e, "connect")
    def configure(conn, record):
        for sql in ("busy_timeout=5000", "foreign_keys=ON", "journal_mode=WAL"):
            conn.execute("pragma " + sql)

    return e


def current():
    return engine(os.getenv("ASL_DB_PATH", "study.db"))


def migrate():
    cfg = Config()
    cfg.set_main_option("script_location", "backend/app/db/migrations")
    with current().begin() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "head")


class Store:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, *params):
        return self.conn.exec_driver_sql(sql, params)

    def rows(self, sql, *params):
        return [dict(r) for r in self.execute(sql, *params).mappings()]

    def one(self, sql, *params):
        r = self.execute(sql, *params).mappings().first()
        return dict(r) if r else None

    def get(self, table, id):
        return self.one(f"select * from {table} where id=?", id)

    def put(self, table, *, conflict="", **fields):
        fields["created_at"] = fields["updated_at"] = now()
        tail = ""
        if conflict == "ignore":
            tail = " ON CONFLICT DO NOTHING"
        elif conflict:
            keys = [
                k for k in fields if k not in (conflict, "created_at", "updated_at")
            ]
            assignments = ",".join(f"{k}=excluded.{k}" for k in keys + ["updated_at"])
            changed = " OR ".join(f"{k} IS NOT excluded.{k}" for k in keys)
            tail = f" ON CONFLICT({conflict}) DO UPDATE SET {assignments} WHERE ({changed})"
            if "origin" in fields:
                tail += " AND origin=excluded.origin"
        self.execute(
            f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join('?' for _ in fields)})"
            + tail,
            *fields.values(),
        )
        return fields.get("id")

    def update(self, table, id, **fields):
        fields["updated_at"] = now()
        self.execute(
            f"UPDATE {table} SET " + ",".join(k + "=?" for k in fields) + " WHERE id=?",
            *fields.values(),
            id,
        )

    def settings(self):
        return {
            r["key"]: json.loads(r["value_json"])
            for r in self.rows("select * from settings")
        }


@contextmanager
def transaction(write=False):
    with current().begin() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE" if write else "BEGIN")
        yield Store(conn)
