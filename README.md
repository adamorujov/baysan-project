
# BAYSAN Backend

Backend application for BAYSAN MMC website.

## Technologies

- Python
- Django
- Django REST Framework
- MySQL / SQLite
- JWT Authentication

## Installation

Clone the repository:

    git clone <repository-url>

Enter the project directory:

    cd baysan-backend

Create virtual environment:

    python -m venv venv

Activate virtual environment:

Windows:

    venv\Scripts\activate

Install dependencies:

    pip install -r requirements.txt

Create environment file:

    copy .env.example .env

Run migrations:

    python manage.py migrate

Create superuser:

    python manage.py createsuperuser

Start development server:

    python manage.py runserver
