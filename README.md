# PostgreSQL: базовое домашнее задание

Учебный проект для проверки подключения Python к PostgreSQL. Скрипт выводит версию сервера и существующие строки из таблицы `public.users`. Он не создаёт и не изменяет таблицы и не добавляет записи.

## Требования

- Windows;
- Python 3;
- доступный сервер PostgreSQL;
- база данных `test` с таблицей `public.users`.

## Запуск в Windows PowerShell

1. Откройте PowerShell и перейдите в папку проекта.

2. Создайте виртуальное окружение:

   ```powershell
   python -m venv venv
   ```

3. Активируйте виртуальное окружение:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

4. Установите зависимости:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Если файла `.env` ещё нет, создайте его из примера:

   ```powershell
   Copy-Item .env.example .env
   ```

6. Откройте `.env` и укажите пароль PostgreSQL. Параметры подключения должны иметь следующий вид:

   ```text
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=test
   DB_USER=postgres
   DB_PASSWORD=ваш_пароль
   ```

   В примере указана роль `postgres`, но локально может использоваться роль `user`. Укажите в `DB_USER` роль, созданную в вашей PostgreSQL.

7. Если таблица `public.users` ещё не создана, выполните в pgAdmin следующий SQL-запрос:

   ```sql
   CREATE TABLE public.users (
       id SERIAL PRIMARY KEY,
       name TEXT NOT NULL,
       age INTEGER CHECK (age >= 0)
   );
   ```

8. Создайте записи в `public.users` вручную через pgAdmin, затем запустите программу:

   ```powershell
   python main.py
   ```

После успешного запуска в консоли появятся сообщение о подключении, версия PostgreSQL и строки из `public.users`.

## Инструкция по драйверу PostgreSQL

Файл `postgres_driver.py` содержит класс `PostgreSQLDriver` для работы с таблицей `public.users`. Внутри драйвера загружается `.env`, создаётся подключение к PostgreSQL и гарантированно закрывается после каждого вызова метода.

### Подготовка внешнего проекта

1. Скопируйте в проект `postgres_driver.py`.
2. Установите зависимости из `requirements.txt`:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Создайте рядом с запускаемым файлом `.env` по образцу `.env.example` и укажите параметры вашей базы.
4. Импортируйте и создайте экземпляр класса:

```python
from postgres_driver import PostgreSQLDriver

database = PostgreSQLDriver()
users = database.get_all_users()
print(users)
```

### Методы драйвера

| Метод | Назначение | Результат |
| --- | --- | --- |
| `get_server_version()` | Проверяет подключение и получает версию PostgreSQL. | Строка с версией сервера. |
| `create_user(name, age)` | Создаёт строку в `public.users`. Идентификатор назначает PostgreSQL. | Кортеж `(id, name, age)`. |
| `get_user_by_id(user_id)` | Ищет пользователя по идентификатору. | Кортеж `(id, name, age)` или `None`. |
| `get_all_users()` | Получает всех пользователей по возрастанию `id`. | Список кортежей. |
| `update_user(user_id, name, age)` | Изменяет имя и возраст пользователя. | Изменённый кортеж или `None`, если `id` не найден. |
| `delete_user(user_id)` | Удаляет пользователя. | `True`, если строка удалена, иначе `False`. |

Параметр `name` обязателен и должен быть непустой строкой. Параметр `age` должен быть целым неотрицательным числом. При недопустимых данных драйвер возбуждает `RuntimeError` с текстом исходной ошибки.

При ошибке подключения или запроса драйвер возбуждает `RuntimeError` с описанием проблемы. Его можно обработать в коде проекта:

```python
from postgres_driver import PostgreSQLDriver

try:
    database = PostgreSQLDriver()
    user = database.get_user_by_id(1)
    print(user)
except RuntimeError as error:
    print(f"Ошибка работы с базой: {error}")
```

### Пример в `main.py`

`main.py` — готовый минимальный пример использования драйвера. Он вызывает `get_server_version()` и `get_all_users()`, выводит результат в консоль и **не изменяет** данные.

Методы ниже изменяют таблицу, поэтому вызывайте их только в нужном месте программы:

```python
# id создаётся PostgreSQL автоматически:
# database.create_user("Анна", 25)
# database.update_user(1, "Анна", 26)
# database.delete_user(1)
```

## Файлы настроек

- `.env` содержит локальные параметры подключения и исключён из Git;
- `.env.example` содержит безопасный шаблон без реального пароля.
