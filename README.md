# SCREENSHOTER APP

Easy and fast app for making, deleting, and storing screenshots.

![Interface screenshot](docs/preview.png)

## Technologies used
* **Language:** Python 3.12
* **Frameworks:** FastAPI, Pytest
* **Database:** PostgreSQL

## Fast start

1. **Clone the repository:**
   ```bash
   git clone git@github.com:uamonolitt/screenshoter-app.git
   cd screenshoter-app
   ```

2. **Create virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure .env file:**
   Copy file `.env.example` in `.env` and write your secrets:
   ```bash
   cp .env.example .env
   ```

4. **Run the server:**
   ```bash
   uvicorn src.main:app --reload --port 8000 --host 127.0.0.1
   ```
   After starting the server, API documentation will be available here: `http://127.0.0.1:8000/docs`