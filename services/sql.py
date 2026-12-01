import sqlite3
import discord
import os
from contextlib import closing

def init_vc_db(self):
    
    os.makedirs("/app/data", exist_ok=True)
    with closing(sqlite3.connect("/app/data/VC.db", timeout=10)) as conn:
        with conn:

            cursor = conn.cursor()
            cursor.execute("PRAGMA journal_mode = WAL;")
            cursor.execute("""                              
                CREATE TABLE IF NOT EXISTS private_vcs_generators (
                    channel_id INTEGER PRIMARY KEY
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS private_vcs (
                channel_id INTEGER NOT NULL,
                owner_id INTEGER NOT NULL,
                user_limit INTEGER NOT NULL,
                PRIMARY KEY (channel_id)
                )
            """)

            conn.commit()


def insert_generator_sql(self, channel_id: int):
    with closing(sqlite3.connect("/app/data/VC.db", timeout=10)) as conn:
        with conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO private_vcs_generators (channel_id)
                VALUES (?)

            """, (channel_id,))


def update_vc_owner_sql(self, channel_id: int, new_owner_id: int):
    with closing(sqlite3.connect("/app/data/VC.db", timeout=10)) as conn:
        with conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE private_vcs
                SET owner_id = ?
                WHERE channel_id = ?
            """, (new_owner_id, channel_id))


def delete_vc_sql(self, channel_id: int):
    with closing(sqlite3.connect("/app/data/VC.db", timeout=10)) as conn:
        with conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM private_vcs
                WHERE channel_id = ?
            """, (channel_id,))


def delete_generator_sql(self, channel_id: int):
    with closing(sqlite3.connect("/app/data/VC.db", timeout=10)) as conn:
        with conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM private_vcs_generators
                WHERE channel_id = ?
            """, (channel_id,))


def get_all_generators_sql(self) -> list[int]:
    with closing(sqlite3.connect("/app/data/VC.db", timeout=10)) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT channel_id FROM private_vcs_generators")
        return [row[0] for row in cursor.fetchall()]