# Food Assistance API

A backend that lists food assistance places in Corpus Christi.

## Run it

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    cp .env.example .env

In .env, set:

- DATABASE_URL=sqlite:///food_assistance.db
- JWT_SECRET to a random string of at least 32 characters

Then:

    export FLASK_APP="food_assistance:create_app('development')"
    flask db upgrade
    flask run --port 5001

## Where things live

- food_assistance/__init__.py: builds the app
- food_assistance/routes.py: the URLs
- food_assistance/models.py: database tables
- food_assistance/auth.py: checks tokens and roles
- food_assistance/extensions.py: database and migration tools
- config.py: settings
- migrations/: database changes
