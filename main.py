"""
Информационная система "Телефонный справочник".
Позволяет добавлять, искать, удалять и показывать контакты.
"""

from flask import Flask, request, render_template_string

app = Flask(__name__)

# Хранилище контактов в памяти (для учебного проекта)
contacts = {}


def add_contact(name, phone):
    """
    Добавляет контакт в справочник.

    Args:
        name (str): имя контакта.
        phone (str): номер телефона.

    Returns:
        bool: True, если контакт добавлен успешно.
    """
    contacts[name] = phone
    return True


def search_contact(name):
    """
    Ищет контакт по имени.

    Args:
        name (str): имя контакта для поиска.

    Returns:
        str or None: номер телефона или None, если не найден.
    """
    return contacts.get(name)


def delete_contact(name):
    """
    Удаляет контакт по имени.

    Args:
        name (str): имя контакта для удаления.

    Returns:
        bool: True, если удалён, False если не найден.
    """
    if name in contacts:
        del contacts[name]
        return True
    return False


def get_all_contacts():
    """
    Возвращает все контакты справочника.

    Returns:
        dict: словарь всех контактов.
    """
    return contacts


PAGE = """
<h1>Телефонный справочник</h1>
<form method="post">
  <input name="name" placeholder="Имя">
  <input name="phone" placeholder="Телефон">
  <button>Добавить</button>
</form>
<h2>Контакты</h2>
<ul>
{% for n, p in items.items() %}
  <li>{{ n }}: {{ p }}</li>
{% endfor %}
</ul>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    """
    Главная страница: показывает все контакты и форму добавления.

    Returns:
        str: HTML-страница.
    """
    if request.method == "POST":
        name = request.form.get("name", "")
        phone = request.form.get("phone", "")
        if name and phone:
            add_contact(name, phone)
    return render_template_string(PAGE, items=get_all_contacts())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)