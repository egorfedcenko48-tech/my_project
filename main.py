"""
Информационная система "Телефонный справочник" на Flask с базой данных SQLite.
Реализованы CRUD-операции: Create, Read, Update, Delete.
Данные хранятся в файле базы данных contacts.db.
"""

import sqlite3
from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)
DB_NAME = "contacts.db"


def get_db_connection():
    """
    Открывает соединение с базой данных SQLite.

    Returns:
        sqlite3.Connection: объект соединения с БД, строки в виде словарей.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Инициализирует базу данных: создаёт таблицу contacts, если её нет.
    Поля: id (ключ), name (имя), phone (телефон).
    """
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


# --- CREATE (создание) ---
def create_contact(name, phone):
    """
    Добавляет новый контакт в базу данных (операция Create).

    Args:
        name (str): имя контакта.
        phone (str): номер телефона.

    Returns:
        int: id созданной записи.
    """
    conn = get_db_connection()
    cursor = conn.execute(
        "INSERT INTO contacts (name, phone) VALUES (?, ?)", (name, phone)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


# --- READ (чтение) ---
def get_all_contacts():
    """
    Возвращает все контакты из базы данных (операция Read, список).

    Returns:
        list: список записей с полями id, name, phone.
    """
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM contacts").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_contact(contact_id):
    """
    Возвращает один контакт по id (операция Read, запись).

    Args:
        contact_id (int): идентификатор контакта.

    Returns:
        dict or None: контакт или None, если не найден.
    """
    conn = get_db_connection()
    row = conn.execute(
        "SELECT * FROM contacts WHERE id = ?", (contact_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# --- UPDATE (обновление) ---
def update_contact(contact_id, name, phone):
    """
    Обновляет данные существующего контакта (операция Update).

    Args:
        contact_id (int): идентификатор контакта.
        name (str): новое имя.
        phone (str): новый номер телефона.

    Returns:
        bool: True, если запись изменена.
    """
    conn = get_db_connection()
    conn.execute(
        "UPDATE contacts SET name = ?, phone = ? WHERE id = ?",
        (name, phone, contact_id),
    )
    conn.commit()
    conn.close()
    return True


# --- DELETE (удаление) ---
def delete_contact(contact_id):
    """
    Удаляет контакт из базы данных (операция Delete).

    Args:
        contact_id (int): идентификатор контакта.

    Returns:
        bool: True, если запись удалена.
    """
    conn = get_db_connection()
    conn.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    conn.commit()
    conn.close()
    return True


PAGE = """
<h1>Телефонный справочник</h1>

<h2>Добавить контакт (Create)</h2>
<form method="post" action="{{ url_for('create') }}">
  <input name="name" placeholder="Имя" required>
  <input name="phone" placeholder="Телефон" required>
  <button>Добавить</button>
</form>

<h2>Контакты (Read)</h2>
<table border="1" cellpadding="6">
  <tr><th>ID</th><th>Имя</th><th>Телефон</th><th>Действия</th></tr>
  {% for c in items %}
  <tr>
    <td>{{ c.id }}</td>
    <td>{{ c.name }}</td>
    <td>{{ c.phone }}</td>
    <td>
      <form method="post" action="{{ url_for('delete', contact_id=c.id) }}" style="display:inline">
        <button onclick="return confirm('Удалить?')">Удалить</button>
      </form>
    </td>
  </tr>
  {% endfor %}
</table>

<h2>Изменить контакт (Update)</h2>
<form method="post" action="{{ url_for('update') }}">
  <input name="contact_id" placeholder="ID" required>
  <input name="name" placeholder="Новое имя" required>
  <input name="phone" placeholder="Новый телефон" required>
  <button>Сохранить изменения</button>
</form>
"""


@app.route("/")
def index():
    """
    Главная страница: показывает все контакты из БД и формы CRUD.

    Returns:
        str: HTML-страница.
    """
    return render_template_string(PAGE, items=get_all_contacts())


@app.route("/create", methods=["POST"])
def create():
    """
    Обработчик создания контакта (Create). Читает данные формы, пишет в БД.

    Returns:
        Response: редирект на главную.
    """
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    if name and phone:
        create_contact(name, phone)
    return redirect(url_for("index"))


@app.route("/update", methods=["POST"])
def update():
    """
    Обработчик обновления контакта (Update). Ищет по id, меняет поля.

    Returns:
        Response: редирект на главную.
    """
    cid = request.form.get("contact_id")
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    if cid and name and phone:
        update_contact(int(cid), name, phone)
    return redirect(url_for("index"))


@app.route("/delete/<int:contact_id>", methods=["POST"])
def delete(contact_id):
    """
    Обработчик удаления контакта (Delete).

    Args:
        contact_id (int): id записи для удаления.

    Returns:
        Response: редирект на главную.
    """
    delete_contact(contact_id)
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)