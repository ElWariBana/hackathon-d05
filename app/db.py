"""Persistencia y usuarios (SQLite). Solo biblioteca estándar: sin dependencias nuevas.

Guarda por usuario: decisiones de producción, cierres del día y la conversación con el
asistente. El archivo es datos/app.db (o la ruta en D05_DB) y NO se sube al repo.

Usuarios de prueba (SINTÉTICOS, solo para la demo): ver USUARIOS_DEMO.
Las contraseñas se guardan con hash PBKDF2 + sal; nunca en texto plano en la base.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

RUTA_DB = Path(os.environ.get("D05_DB") or Path(__file__).resolve().parent.parent / "datos" / "app.db")

# Cuentas de prueba: (usuario, clave, nombre visible, local). Datos inventados.
USUARIOS_DEMO = [
    ("demo", "demo1234", "Encargada de prueba", "Panadería de barrio (demo)"),
    ("jurado", "jurado2026", "Jurado Hackathon", "Panadería de barrio (demo)"),
]

ITER = 120_000  # iteraciones PBKDF2


@contextmanager
def _con():
    con = sqlite3.connect(RUTA_DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        yield con
        con.commit()
    finally:
        con.close()


def _hash(clave: str, sal: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), sal, ITER).hex()


def iniciar() -> None:
    """Crea las tablas si no existen y siembra los usuarios de prueba."""
    RUTA_DB.parent.mkdir(parents=True, exist_ok=True)
    with _con() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios(
            id INTEGER PRIMARY KEY, usuario TEXT UNIQUE NOT NULL, nombre TEXT NOT NULL,
            local TEXT NOT NULL, sal TEXT NOT NULL, clave_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS decisiones(
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id), fecha TEXT NOT NULL,
            producto TEXT NOT NULL, lluvia_mm REAL, sugerida INTEGER, decidida INTEGER,
            accion TEXT, hora TEXT, actualizado TEXT,
            PRIMARY KEY(usuario_id, fecha, producto));
        CREATE TABLE IF NOT EXISTS cierres(
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id), fecha TEXT NOT NULL,
            producto TEXT NOT NULL, producido INTEGER, vendido INTEGER, agotado INTEGER,
            hora_quiebre TEXT, actualizado TEXT,
            PRIMARY KEY(usuario_id, fecha, producto));
        CREATE TABLE IF NOT EXISTS chat(
            id INTEGER PRIMARY KEY, usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
            rol TEXT NOT NULL, texto TEXT NOT NULL, creado TEXT NOT NULL);
        """)
        for usuario, clave, nombre, local in USUARIOS_DEMO:
            if not c.execute("SELECT 1 FROM usuarios WHERE usuario=?", (usuario,)).fetchone():
                sal = secrets.token_bytes(16)
                c.execute("INSERT INTO usuarios(usuario,nombre,local,sal,clave_hash) VALUES(?,?,?,?,?)",
                          (usuario, nombre, local, sal.hex(), _hash(clave, sal)))


def autenticar(usuario: str, clave: str) -> dict | None:
    """Devuelve {id, usuario, nombre, local} si la clave es correcta; si no, None."""
    with _con() as c:
        f = c.execute("SELECT * FROM usuarios WHERE usuario=?", (usuario.strip().lower(),)).fetchone()
    sal = bytes.fromhex(f["sal"]) if f else b"\0" * 16   # mismo costo aunque no exista
    ok = hmac.compare_digest(_hash(clave, sal), f["clave_hash"] if f else "0" * 64)
    if not (f and ok):
        return None
    return {"id": f["id"], "usuario": f["usuario"], "nombre": f["nombre"], "local": f["local"]}


def _ahora() -> str:
    return datetime.now().isoformat(timespec="seconds")


# ---------- Decisiones ----------
def guardar_decision(uid: int, d: dict) -> None:
    with _con() as c:
        c.execute("""INSERT INTO decisiones VALUES(?,?,?,?,?,?,?,?,?)
            ON CONFLICT(usuario_id,fecha,producto) DO UPDATE SET lluvia_mm=excluded.lluvia_mm,
            sugerida=excluded.sugerida, decidida=excluded.decidida, accion=excluded.accion,
            hora=excluded.hora, actualizado=excluded.actualizado""",
                  (uid, d["fecha"], d["producto"], float(d["lluvia_mm"]), int(d["sugerida"]),
                   int(d["decidida"]), d["accion"], d["hora"], _ahora()))


def borrar_decision(uid: int, fecha: str, producto: str) -> None:
    with _con() as c:
        c.execute("DELETE FROM decisiones WHERE usuario_id=? AND fecha=? AND producto=?",
                  (uid, fecha, producto))


def cargar_decisiones(uid: int) -> dict:
    """(fecha, producto) -> dict, el mismo formato que usa la app en memoria."""
    with _con() as c:
        filas = c.execute("""SELECT fecha,producto,lluvia_mm,sugerida,decidida,accion,hora
                             FROM decisiones WHERE usuario_id=?""", (uid,)).fetchall()
    return {(f["fecha"], f["producto"]): dict(f) for f in filas}


# ---------- Cierres ----------
def guardar_cierre(uid: int, fecha: str, cierre) -> None:
    """cierre: DataFrame de la pestaña (Producto, Producido, Vendido, ¿Se agotó?, ¿A qué hora?)."""
    with _con() as c:
        for _, f in cierre.iterrows():
            c.execute("""INSERT INTO cierres VALUES(?,?,?,?,?,?,?,?)
                ON CONFLICT(usuario_id,fecha,producto) DO UPDATE SET producido=excluded.producido,
                vendido=excluded.vendido, agotado=excluded.agotado,
                hora_quiebre=excluded.hora_quiebre, actualizado=excluded.actualizado""",
                      (uid, fecha, f["Producto"], int(f["Producido"]), int(f["Vendido"]),
                       int(bool(f["¿Se agotó?"])), str(f["¿A qué hora?"]), _ahora()))


def cargar_cierres(uid: int) -> dict:
    """fecha -> DataFrame con las columnas de la pestaña Cierre (+ fecha)."""
    import pandas as pd
    with _con() as c:
        filas = c.execute("""SELECT fecha,producto,producido,vendido,agotado,hora_quiebre
                             FROM cierres WHERE usuario_id=? ORDER BY fecha,rowid""", (uid,)).fetchall()
    if not filas:
        return {}
    df = pd.DataFrame([dict(f) for f in filas]).rename(columns={
        "producto": "Producto", "producido": "Producido", "vendido": "Vendido",
        "agotado": "¿Se agotó?", "hora_quiebre": "¿A qué hora?"})
    df["¿Se agotó?"] = df["¿Se agotó?"].astype(bool)
    return {fecha: g.reset_index(drop=True) for fecha, g in df.groupby("fecha")}


# ---------- Chat ----------
def guardar_mensaje(uid: int, rol: str, texto: str) -> None:
    with _con() as c:
        c.execute("INSERT INTO chat(usuario_id,rol,texto,creado) VALUES(?,?,?,?)",
                  (uid, rol, texto, _ahora()))


def cargar_chat(uid: int, limite: int = 200) -> list[tuple[str, str]]:
    with _con() as c:
        filas = c.execute("""SELECT rol,texto FROM (SELECT * FROM chat WHERE usuario_id=?
                             ORDER BY id DESC LIMIT ?) ORDER BY id""", (uid, limite)).fetchall()
    return [(f["rol"], f["texto"]) for f in filas]
