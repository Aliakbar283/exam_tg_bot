import os
import asyncpg
from dotenv import load_dotenv

load_dotenv()


async def connection():
    return await asyncpg.connect(
        user="postgres",
        password=os.getenv("password_db"),
        database="support_bot",
        host="localhost",
        port=5432,
    )


async def execute(query, *args):
    con = await connection()
    try:
        await con.execute(query, *args)
    finally:
        await con.close()


async def fetch(query, *args):
    con = await connection()
    try:
        return await con.fetch(query, *args)
    finally:
        await con.close()


async def create_table():
    await execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id SERIAL PRIMARY KEY,
            user_id BIGINT NOT NULL,
            subject VARCHAR(255) NOT NULL,
            status VARCHAR(10) DEFAULT 'open',
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)

    await execute("""
        CREATE TABLE IF NOT EXISTS ticket_replies (
            id SERIAL PRIMARY KEY,
            ticket_id INT REFERENCES tickets(id) ON DELETE CASCADE,
            author VARCHAR(10) NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    return True


async def add_ticket(user_id: int, subject: str):
    await execute(
        "INSERT INTO tickets (user_id, subject) VALUES ($1, $2)",
        user_id,
        subject,
    )


async def show_tickets(user_id: int):
    return await fetch(
        "SELECT * FROM tickets WHERE user_id = $1 ORDER BY id ASC",
        user_id,
    )


async def get_ticket(ticket_id: int):
    rows = await fetch("SELECT * FROM tickets WHERE id = $1", ticket_id)
    return rows[0] if rows else None


async def add_reply(ticket_id: int, message: str, author: str = "user"):
    await execute(
        "INSERT INTO ticket_replies (ticket_id, author, message) VALUES ($1, $2, $3)",
        ticket_id,
        author,
        message,
    )


async def show_replies(ticket_id: int):
    return await fetch(
        "SELECT * FROM ticket_replies WHERE ticket_id = $1 ORDER BY created_at ASC, id ASC",
        ticket_id,
    )


async def change_status(ticket_id: int, status: str):
    await execute(
        "UPDATE tickets SET status = $1 WHERE id = $2",
        status,
        ticket_id,
    )
