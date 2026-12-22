"""
Информационная система "Телефонный справочник".
Реализована на стандартной библиотеке Python (http.server + sqlite3),
поэтому НЕ требует установки сторонних пакетов и запускается одной
командой python main.py в любом окружении Python 3.
Поддерживаются CRUD-операции: Create, Read, Update, Delete.
Данные хранятся в файле базы данных SQLite (contacts.db).
"""

import sqlite3
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contacts.db")
PORT = 8000


def get_db_connection():
    """Открывает соединение с базой данных SQLite.

    Returns:
        sqlite3.Connection: соединение, строки в виде словарей.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Создаёт таблицу contacts, если её ещё нет.

    Вызывается автоматически при запуске, поэтому база готова к работе
    независимо от того, из какой папки запущен скрипт.
    """
    conn = get_db_connection()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS contacts ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "name TEXT NOT NULL, "
        "phone TEXT NOT NULL)"
    )
    conn.commit()
    conn.close()


# --- CREATE (создание) ---
def create_contact(name, phone):
    """Добавляет контакт в базу данных (Create).

    Args:
        name (str): имя контакта.
        phone (str): номер телефона.

    Returns:
        int: идентификатор созданной записи.
    """
    conn = get_db_connection()
    cur = conn.execute(
        "INSERT INTO contacts (name, phone) VALUES (?, ?)", (name, phone)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


# --- READ (чтение) ---
def get_all_contacts():
    """Возвращает все контакты из базы данных (Read).

    Returns:
        list: список словарей с ключами id, name, phone.
    """
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM contacts ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# --- UPDATE (обновление) ---
def update_contact(contact_id, name, phone):
    """Обновляет существующий контакт по id (Update).

    Args:
        contact_id (int): идентификатор контакта.
        name (str): новое имя.
        phone (str): новый номер телефона.
    """
    conn = get_db_connection()
    conn.execute(
        "UPDATE contacts SET name = ?, phone = ? WHERE id = ?",
        (name, phone, contact_id),
    )
    conn.commit()
    conn.close()


# --- DELETE (удаление) ---
def delete_contact(contact_id):
    """Удаляет контакт по id из базы данных (Delete).

    Args:
        contact_id (int): идентификатор контакта.
    """
    conn = get_db_connection()
    conn.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    conn.commit()
    conn.close()


def render_page():
    """Формирует HTML-страницу справочника с таблицей и CRUD-формами.

    Returns:
        bytes: готовая HTML-страница для отправки клиенту.
    """
    rows = ""
    for c in get_all_contacts():
        rows += (
            "<tr><td>{}</td><td>{}</td><td>{}</td><td>"
            "<form method='post' action='/delete' style='display:inline'>"
            "<input type='hidden' name='id' value='{}'>"
            "<button onclick=\"return confirm('Удалить?')\">Удалить</button>"
            "</form></td></tr>".format(c["id"], c["name"], c["phone"], c["id"])
        )
    html = (
        "<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
        "<title>Телефонный справочник</title></head><body>"
        "<h1>Телефонный справочник</h1>"
        "<h2>Добавить контакт (Create)</h2>"
        "<form method='post' action='/add'>"
        "<input name='name' placeholder='Имя' required>"
        "<input name='phone' placeholder='Телефон' required>"
        "<button>Добавить</button></form>"
        "<h2>Контакты (Read)</h2>"
        "<table border='1' cellpadding='6'>"
        "<tr><th>ID</th><th>Имя</th><th>Телефон</th><th>Действия</th></tr>"
        + rows +
        "</table>"
        "<h2>Изменить контакт (Update)</h2>"
        "<form method='post' action='/update'>"
        "<input name='id' placeholder='ID' required>"
        "<input name='name' placeholder='Новое имя' required>"
        "<input name='phone' placeholder='Новый телефон' required>"
        "<button>Сохранить изменения</button></form>"
        "</body></html>"
    )
    return html.encode("utf-8")


def read_form(handler):
    """Читает и парсит данные HTML-формы из тела POST-запроса.

    Args:
        handler (BaseHTTPRequestHandler): обработчик запроса.

    Returns:
        dict: поля формы (значения — списки строк).
    """
    length = int(handler.headers.get("Content-Length", 0))
    body = handler.rfile.read(length).decode("utf-8")
    return parse_qs(body)


class Handler(BaseHTTPRequestHandler):
    """HTTP-обработчик: раздаёт страницу и принимает CRUD-запросы."""

    def _redirect(self):
        """Отправляет клиенту редирект на главную после POST."""
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def do_GET(self):
        """GET /: возвращает страницу со списком контактов (Read)."""
        if urlparse(self.path).path == "/":
            content = render_page()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404)

    def do_POST(self):
        """POST: обрабатывает операции Create / Update / Delete."""
        path = urlparse(self.path).path
        form = read_form(self)
        if path == "/add":
            name = form.get("name", [""])[0].strip()
            phone = form.get("phone", [""])[0].strip()
            if name and phone:
                create_contact(name, phone)
        elif path == "/update":
            cid = form.get("id", [""])[0].strip()
            name = form.get("name", [""])[0].strip()
            phone = form.get("phone", [""])[0].strip()
            if cid and name and phone:
                update_contact(int(cid), name, phone)
        elif path == "/delete":
            cid = form.get("id", [""])[0].strip()
            if cid:
                delete_contact(int(cid))
        self._redirect()

    def log_message(self, *args):
        """Отключает логирование каждого запроса в консоль."""
        pass


init_db()  # база готова сразу при запуске, независимо от способа старта

if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("ИС запущена. Откройте в браузере: http://localhost:{}".format(PORT))
    server.serve_forever()