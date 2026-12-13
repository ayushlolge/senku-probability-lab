"""Local, cookie-bound lesson storage. Transactions never span HTTP or speech."""
from contextlib import contextmanager, closing
from dataclasses import asdict, fields
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import sqlite3
import tempfile

from challenge import Challenge
from diagnosis import Check
from examples import Studio, Example
from lesson import Lesson, Problem, require


def profile_path():
    root = Path(os.environ.get("LOCALAPPDATA") or Path.home()/".local"/"share")
    return root / "Senku" / "probability.sqlite3"


def digest(text):
    return sha256(text.encode()).hexdigest()


def encode(studio):
    # Keep receipts, observations and attempts in their own tables.
    state = {f.name:getattr(studio,f.name) for f in fields(Lesson)
             if f.name not in {"receipts","attempts","challenge","f"}}
    boards = studio.saved.copy()
    current = studio.example
    if current:
        boards[current.name] = current
    return json.dumps(dict(version=1, lesson=state, rate=str(studio.f), challenge=asdict(studio.challenge),
                           boards={k:asdict(v) for k,v in boards.items()}, current=current.name if current else None))


def decode(raw):
    data = json.loads(raw)
    if data["version"] != 1:
        raise Problem("This lesson needs a different version of Senku.", 503)
    studio = Studio()
    for field in fields(Lesson):
        if field.name in data["lesson"]:
            setattr(studio,field.name,data["lesson"][field.name])
    studio.f = Fraction(data["rate"])
    studio.challenge = Challenge(**data["challenge"])
    studio.saved = {}
    for name, board in data["boards"].items():
        if board["check"]:
            board["check"] = Check(**board["check"])
        studio.saved[name] = Example(**board)
    studio.example = studio.saved.get(data["current"])
    return studio


SCHEMA = """
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS sessions (
  id TEXT PRIMARY KEY, owner_hash TEXT NOT NULL UNIQUE, revision INTEGER NOT NULL,
  state_json TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY, session_id TEXT NOT NULL REFERENCES sessions ON DELETE CASCADE,
  client_id TEXT NOT NULL, revision INTEGER NOT NULL, request_hash TEXT NOT NULL,
  kind TEXT NOT NULL, response_json TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(session_id, client_id), UNIQUE(session_id, revision)
);
CREATE TABLE IF NOT EXISTS attempts (
  event_id INTEGER NOT NULL REFERENCES events ON DELETE CASCADE, answer_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS evidence (
  event_id INTEGER NOT NULL REFERENCES events ON DELETE CASCADE, source TEXT NOT NULL,
  observation_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS evidence_by_event ON evidence(event_id);
CREATE INDEX IF NOT EXISTS attempts_by_event ON attempts(event_id);
PRAGMA user_version=1;
COMMIT;
"""


class LessonStore:
    def __init__(self, path=None):
        self.temp = tempfile.TemporaryDirectory() if path is None else None
        self.path = Path(self.temp.name)/"test.sqlite3" if self.temp else Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.cookie = "senku_" + digest(str(self.path.resolve()))[:16]
        with closing(sqlite3.connect(self.path)) as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                db.executescript(SCHEMA)
            elif version != 1:
                raise RuntimeError("Unsupported Senku database version. Existing data was left intact.")

    def close(self):
        if self.temp:
            self.temp.cleanup()

    @contextmanager
    def transaction(self):
        try:
            with closing(sqlite3.connect(self.path, timeout=2)) as db, db:
                db.execute("PRAGMA foreign_keys=ON")
                db.execute("BEGIN IMMEDIATE")
                yield db
        except sqlite3.Error as exc:
            raise Problem("Could not save local progress. Retry when storage is available.", 503) from exc

    def lookup(self, db, token):
        if not token:
            return None
        row = db.execute("SELECT state_json FROM sessions WHERE owner_hash=?", (digest(token),)).fetchone()
        if not row:
            return None
        s = decode(row[0])
        s.history = [json.loads(item[0]) for item in db.execute(
            "SELECT observation_json FROM evidence JOIN events ON events.id=evidence.event_id "
            "WHERE session_id=? AND source='practice' ORDER BY revision", (s.sid,))]
        return s

    def open(self, token=None):
        with self.transaction() as db:
            s = self.lookup(db, token)
            if not s:
                token = secrets.token_urlsafe(32)
                s = Studio()
                db.execute("INSERT INTO sessions(id,owner_hash,revision,state_json) VALUES(?,?,?,?)",
                           (s.sid, digest(token), 0, encode(s)))
            return s.public(), token

    def submit(self, token, data):
        with self.transaction() as db:
            s = self.lookup(db, token)
            if not s:
                raise Problem("Session expired. Reload the lesson.", 404)
            if type(data) is not dict or type(data.get("event_id")) is not str:
                raise Problem("Invalid lesson request.")
            eid = data["event_id"]
            receipt = db.execute("SELECT request_hash,response_json FROM events WHERE session_id=? AND client_id=?",
                                 (s.sid,eid)).fetchone()
            if receipt:
                s.receipts[eid] = (receipt[0],json.loads(receipt[1]))
                return s.apply(data)
            previous, size = s.revision, len(s.history)
            view = s.apply(data)
            updated = db.execute("UPDATE sessions SET revision=?,state_json=?,updated_at=CURRENT_TIMESTAMP "
                                 "WHERE id=? AND revision=?", (s.revision,encode(s),s.sid,previous))
            if updated.rowcount != 1:
                raise Problem("The lesson has changed. Reload the board.",409)
            event = db.execute("INSERT INTO events(session_id,client_id,revision,request_hash,kind,response_json) "
                               "VALUES(?,?,?,?,?,?)", (s.sid,eid,s.revision,s.receipts[eid][0],
                                                        data["event"]["type"],json.dumps(view))).lastrowid
            for item in s.attempts:
                db.execute("INSERT INTO attempts VALUES(?,?)",(event,json.dumps(item)))
            for source, records in (("practice",s.history[size:]),("check",s.checks),("question",s.questions)):
                for item in records:
                    db.execute("INSERT INTO evidence VALUES(?,?,?)",(event,source,json.dumps(item)))
            return view

    def reset(self, token, data):
        require(data,"session_id","revision","confirm")
        if data["confirm"] != "delete-progress" or type(data["revision"]) is not int:
            raise Problem("Confirm deletion of this profile.")
        with self.transaction() as db:
            s = self.lookup(db, token)
            if not s or data["session_id"]!=s.sid or data["revision"]!=s.revision:
                raise Problem("Progress changed. Reload before resetting.",409)
            db.execute("DELETE FROM sessions WHERE id=?",(s.sid,))
        return {"cleared":True}
