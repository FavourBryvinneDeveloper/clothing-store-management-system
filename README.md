-
# Reen Closet – Clothing Store Management System

A Django-based clothing store management demonstration designed to help manage products, customer orders, inventory and shop sales.

## Features

- Product catalogue management.
- Clothing sizes and product variants.
- Shopping cart and online orders.
- Order processing and dispatch management.
- Automatic stock reservation.
- Stock updates after order cancellation or delivery.
- Physical shop sales recording.
- Stock receiving and restocking.
- Inventory movement history.
- Staff dashboard.

## Technologies Used

- Python
- Django 6.1.4
- SQLite
- HTML
- CSS

## Project Applications

- `catalog` – Product catalogue and variants.
- `orders` – Shopping cart and order management.
- `inventory` – Stock management and movement history.
- `config` – Django project configuration.

## Installation

1. Clone or download the repository.
2. Open the project directory in your terminal.
3. Create a virtual environment:

```bash
py -m venv .venv
```

4. Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

5. Install dependencies:

```bash
py -m pip install -r requirements.txt
```

6. Apply database migrations:

```bash
py manage.py migrate
```

7. Start the development server:

```bash
py manage.py runserver
```

8. Open your browser:

```text
http://127.0.0.1:8000/
```

## Security

This repository is intended for demonstration and development purposes.

- The local SQLite database is excluded.
- Uploaded media and virtual environments are excluded.
- Production secret keys should be provided through environment variables.
- Do not use development settings for public production deployment.

## Project Status

Portfolio demonstration project. Additional testing, production security configuration and deployment are required before real business use.
