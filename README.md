# Collegiate Women in Business Club Events

## Local setup

1. Install the dependencies with `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env` and set `DB_HOST`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` for your MySQL database. Set `SECRET_KEY` to a random value for Flask sessions.
3. Start the app with:

   ```sh
   flask --app app run
   ```

The application currently provides its foundation and landing page; member, event, and signup CRUD will be added separately.
