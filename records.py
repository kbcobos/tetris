import json
import os
import threading
from datetime import datetime
from settings import (
    FIREBASE_CREDS, FIREBASE_COLLECTION,
    TOP_RECORDS_LIMIT, RECORDS_LOCAL,
    DATA_DIR, DEFAULT_LANG, AVAILABLE_LANGS
)


_db = None

def _init_firebase():
    global _db
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore

        if not firebase_admin._apps:
            cred = credentials.Certificate(FIREBASE_CREDS)
            firebase_admin.initialize_app(cred)
        _db = firestore.client()
    except FileNotFoundError:
        print("[records] firebase_credentials.json no encontrado → modo local")
    except Exception as e:
        print(f"[records] Firebase no disponible: {e} → modo local")

_init_firebase()


def _make_record(name: str, score: int, level: int,
                 lines: int, lang: str) -> dict:
    return {
        "name":  name[:20].strip(),
        "score": int(score),
        "level": int(level),
        "lines": int(lines),
        "lang":  lang,
        "date":  datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
    }


def save_record(name: str, score: int, level: int,
                lines: int, lang: str,
                on_done=None, on_error=None):
    """
    Guarda en Firebase de forma asíncrona.
    Siempre guarda también en local como respaldo.
    on_done(record): callback cuando termina.
    on_error(msg):   callback si falla.
    """
    record = _make_record(name, score, level, lines, lang)
    _save_local(record)

    def _task():
        if _db is None:
            if on_error:
                on_error("no_internet")
            return
        try:
            _db.collection(FIREBASE_COLLECTION).add(record)
            if on_done:
                on_done(record)
        except Exception as e:
            print(f"[records] Error al guardar en Firebase: {e}")
            if on_error:
                on_error("no_internet")

    threading.Thread(target=_task, daemon=True).start()


def get_top_records(on_done=None, on_error=None):
    """
    Descarga el top de Firebase de forma asíncrona.
    on_done(list[dict]): lista de récords ordenados.
    on_error(msg): callback si falla.
    """
    def _task():
        if _db is None:
            records = _load_local_top()
            if on_done:
                on_done(records)
            return
        try:
            docs = (
                _db.collection(FIREBASE_COLLECTION)
                   .order_by("score", direction="DESCENDING")
                   .limit(TOP_RECORDS_LIMIT)
                   .stream()
            )
            records = [d.to_dict() for d in docs]
            if on_done:
                on_done(records)
        except Exception as e:
            print(f"[records] Error al leer Firebase: {e}")
            records = _load_local_top()
            if on_done:
                on_done(records)

    threading.Thread(target=_task, daemon=True).start()


def _save_local(record: dict):
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        records = _load_local_all()
        records.append(record)
        with open(RECORDS_LOCAL, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[records] Error al guardar localmente: {e}")


def _load_local_all() -> list[dict]:
    try:
        with open(RECORDS_LOCAL, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _load_local_top() -> list[dict]:
    all_r = _load_local_all()
    all_r.sort(key=lambda x: x.get("score", 0), reverse=True)
    return all_r[:TOP_RECORDS_LIMIT]


_PREFS_FILE = os.path.join(DATA_DIR, "prefs.json")

def load_prefs() -> dict:
    try:
        with open(_PREFS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"lang": DEFAULT_LANG}


def save_prefs(prefs: dict):
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        with open(_PREFS_FILE, "w", encoding="utf-8") as f:
            json.dump(prefs, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[records] Error al guardar preferencias: {e}")
