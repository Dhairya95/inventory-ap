# Inventory management (Django)

Features: login, dashboard, products, categories, search, stock in/out,
history, low-stock warnings.

## 1. Run it (SQLite, no database setup)

In PowerShell, inside this folder:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000 and log in. Add a category, then a product,
then use "Stock in / out" on the product page.

## 2. Switch to MySQL (needs MySQL 8.4 or newer)

Check the version:  SELECT VERSION();

In MySQL Workbench (as root):

    CREATE DATABASE inventorydb CHARACTER SET utf8mb4;
    CREATE USER 'inventory'@'localhost' IDENTIFIED BY 'change-me';
    GRANT ALL PRIVILEGES ON inventorydb.* TO 'inventory'@'localhost';
    GRANT ALL PRIVILEGES ON test_inventorydb.* TO 'inventory'@'localhost';

Then:

    copy .env.example .env
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

MySQL starts empty: data entered in SQLite is not copied over.

## 3. Run the tests

    python manage.py test

## Where to read the code (in this order)

1. inventory/models.py    - the database tables
2. inventory/urls.py      - which address runs which function
3. inventory/views.py     - what each page does
4. inventory/templates/   - the HTML
5. inventory/services.py  - how stock changes safely
6. inventory/forms.py     - input checks
7. inventory/tests.py     - automatic tests

For local learning only. Before putting it online, change DEBUG and SECRET_KEY.
