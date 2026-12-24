"""Пример проекта, использующего драйвер PostgreSQL.

Заполните .env в корне проекта, затем запустите:
    python main.py
"""

import sys

from dotenv import load_dotenv

from postgres_driver import PostgreSQLDriver


def main() -> None:
    try:
        # Настройки загружаются из .env; драйвер использует эти же значения.
        load_dotenv(override=False)
        database = PostgreSQLDriver()

        # Драйвер сам загружает .env и открывает нужное подключение.
        version = database.get_server_version()

        # Пример безопасного чтения: этот код не изменяет данные в таблице.
        users = database.get_all_users()

        print("Подключение к PostgreSQL успешно установлено.")
        print(f"Версия сервера: {version}")
        print("Строки из таблицы public.users:")
        for user in users:
            print(user)
    except (RuntimeError, ValueError) as error:
        print(f"Не удалось подключиться к PostgreSQL: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
