"""Простой модуль для работы с таблицей public.users в PostgreSQL."""

import os

import psycopg2
from dotenv import load_dotenv


REQUIRED_ENVIRONMENT_VARIABLES = (
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
)


class PostgreSQLDriver:
    """Выполняет CRUD-операции с таблицей public.users."""

    def __init__(self) -> None:
        # Загружаем настройки так же, как в main.py.
        load_dotenv(override=False)

    def _get_connection(self):
        """Создаёт подключение к PostgreSQL по настройкам из .env."""
        missing_variables = [
            variable
            for variable in REQUIRED_ENVIRONMENT_VARIABLES
            if not os.getenv(variable)
        ]
        if missing_variables:
            names = ", ".join(missing_variables)
            raise ValueError(f"Не заданы переменные окружения: {names}")

        return psycopg2.connect(
            host=os.environ["DB_HOST"],
            port=os.environ["DB_PORT"],
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
        )

    @staticmethod
    def _validate_user_data(name: str, age: int) -> None:
        """Проверяет обязательное имя и допустимый возраст пользователя."""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Имя пользователя должно быть непустой строкой")
        if isinstance(age, bool) or not isinstance(age, int):
            raise ValueError("Возраст пользователя должен быть целым числом")
        if age < 0:
            raise ValueError("Возраст пользователя не может быть отрицательным")

    def get_server_version(self) -> str:
        """Проверяет подключение и возвращает версию PostgreSQL."""
        connection = None

        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT version();")
                return cursor.fetchone()[0]
        except (psycopg2.Error, ValueError) as error:
            raise RuntimeError(f"Не удалось подключиться к PostgreSQL: {error}") from error
        finally:
            if connection is not None:
                connection.close()

    def create_user(self, name: str, age: int):
        """Создаёт пользователя и возвращает добавленную строку с новым id."""
        connection = None

        try:
            self._validate_user_data(name, age)
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO public.users (name, age)
                    VALUES (%s, %s)
                    RETURNING id, name, age;
                    """,
                    (name, age),
                )
                user = cursor.fetchone()
            connection.commit()
            return user
        except (psycopg2.Error, ValueError) as error:
            if connection is not None:
                connection.rollback()
            raise RuntimeError(f"Не удалось создать пользователя: {error}") from error
        finally:
            if connection is not None:
                connection.close()

    def get_user_by_id(self, user_id: int):
        """Возвращает пользователя по идентификатору или None, если его нет."""
        connection = None

        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, name, age FROM public.users WHERE id = %s;",
                    (user_id,),
                )
                return cursor.fetchone()
        except (psycopg2.Error, ValueError) as error:
            raise RuntimeError(f"Не удалось получить пользователя: {error}") from error
        finally:
            if connection is not None:
                connection.close()

    def get_all_users(self):
        """Возвращает список всех пользователей."""
        connection = None

        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute("SELECT id, name, age FROM public.users ORDER BY id;")
                return cursor.fetchall()
        except (psycopg2.Error, ValueError) as error:
            raise RuntimeError(f"Не удалось получить пользователей: {error}") from error
        finally:
            if connection is not None:
                connection.close()

    def update_user(self, user_id: int, name: str, age: int):
        """Обновляет имя и возраст пользователя, возвращает изменённую строку."""
        connection = None

        try:
            self._validate_user_data(name, age)
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE public.users
                    SET name = %s, age = %s
                    WHERE id = %s
                    RETURNING id, name, age;
                    """,
                    (name, age, user_id),
                )
                user = cursor.fetchone()
            connection.commit()
            return user
        except (psycopg2.Error, ValueError) as error:
            if connection is not None:
                connection.rollback()
            raise RuntimeError(f"Не удалось обновить пользователя: {error}") from error
        finally:
            if connection is not None:
                connection.close()

    def delete_user(self, user_id: int) -> bool:
        """Удаляет пользователя и возвращает True, если строка была удалена."""
        connection = None

        try:
            connection = self._get_connection()
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM public.users WHERE id = %s RETURNING id;",
                    (user_id,),
                )
                deleted_user = cursor.fetchone()
            connection.commit()
            return deleted_user is not None
        except (psycopg2.Error, ValueError) as error:
            if connection is not None:
                connection.rollback()
            raise RuntimeError(f"Не удалось удалить пользователя: {error}") from error
        finally:
            if connection is not None:
                connection.close()
