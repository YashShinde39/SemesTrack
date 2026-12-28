# SemesTrack

SemesTrack is my personal project: a study companion for school and college students. The idea is to keep subjects, assignment deadlines, exam scores, skills and study material in one place instead of spread across folders, chats and calendars.

I'm building it while following Tech With Tim's FastAPI course, [Learn Fast API With This ONE Project](https://youtu.be/SR5NYCdzKkc), and changing it to fit the features I want.

## Where it stands

The project is in an early stage. What works today:

- Sign up and log in with email and password
- Upload study material (documents, images and videos) with a caption
- See your own uploads, newest first
- Delete your own uploads

What I plan to add:

- Study section organised by subject or course
- Assignment deadlines, with the latest listed on top
- Tests, quizzes and exams, with scores and upcoming dates
- Progress tracking for courses and skills
- A place for other important dates
- Google login
- Calendar sync

## Built with

| What | Used for |
| --- | --- |
| [FastAPI](https://fastapi.tiangolo.com/) | The API |
| [Uvicorn](https://www.uvicorn.org/) | Running the server |
| [FastAPI Users](https://fastapi-users.github.io/fastapi-users/) | Accounts and JWT authentication |
| [SQLAlchemy](https://www.sqlalchemy.org/) with aiosqlite | Database (SQLite for now) |
| [ImageKit](https://imagekit.io/) | Storing uploaded files |
| [Streamlit](https://streamlit.io/) | A simple web frontend |
| python-dotenv | Loading settings from `.env` |

`asyncpg` is also listed as a dependency, for a later move to PostgreSQL. It isn't used yet.

## Requirements

- [uv](https://docs.astral.sh/uv/getting-started/installation/) to manage Python and packages
- Python 3.14 or newer (uv can install it for you)
- Git
- A free [ImageKit](https://imagekit.io/) account for file uploads

The exact package versions are in `pyproject.toml` and `uv.lock`.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YashShinde39/SemesTrack.git
cd SemesTrack
```

### 2. Install the dependencies

```bash
uv sync
```

### 3. Create a `.env` file

Put it in the project folder:

```env
JWT_SECRET=a-long-random-string
IMAGEKIT_PRIVATE_KEY=your-private-key
IMAGEKIT_PUBLIC_KEY=your-public-key
IMAGEKIT_URL=https://ik.imagekit.io/your-imagekit-id
```

You can generate a value for `JWT_SECRET` with:

```bash
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

The three ImageKit values are in your ImageKit dashboard under the developer options. Keep `.env` private. It's already in `.gitignore`.

## Running the app

Start the API:

```bash
uv run python main.py
```

It runs at `http://localhost:8000`, and the database tables are created on startup.

Then, in a second terminal, start the frontend:

```bash
uv run streamlit run frontend.py
```

Streamlit prints the address to open, usually `http://localhost:8501`. If your API runs somewhere else, set `API_URL` before starting the frontend.

## Using SemesTrack

1. **Create an account.** Type your email and a password, press Enter, then click **Sign Up**.
2. **Log in.** Click **Login** with the same details.
3. **Upload something.** Open **Upload** in the sidebar, choose a file, write a short caption and click **Upload**.
4. **Find it again.** The **Materials** page lists your uploads. You can view images and videos there, open documents, or delete anything you no longer need.

The frontend accepts PDF, Word and Excel files, PNG and JPEG images, and MP4, AVI, MOV, MKV and WebM videos.

A login lasts one hour. After that you'll need to sign in again.

## Using the API directly

FastAPI generates interactive documentation at `http://localhost:8000/docs`, which is the easiest way to try the endpoints.

| Method | Endpoint | What it does |
| --- | --- | --- |
| POST | `/auth/register` | Create an account |
| POST | `/auth/jwt/login` | Log in and get a token |
| POST | `/auth/jwt/logout` | Log out |
| GET, PATCH | `/users/me` | View or update your account |
| POST | `/upload` | Upload a file (`file`, `caption`, optional `sub_name`) |
| GET | `/feed` | List your uploads |
| DELETE | `/delete/{material_id}` | Delete one of your uploads |

FastAPI Users also provides password reset, email verification and user management routes. All of them are listed in `/docs`.

An example with `curl`:

```bash
# Create an account
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "student@example.com", "password": "choose-a-password"}'

# Log in, then copy the access_token from the response
curl -X POST http://localhost:8000/auth/jwt/login \
  -d "username=student@example.com&password=choose-a-password"

TOKEN="paste-your-token-here"

# Upload a file
curl -X POST http://localhost:8000/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@notes.pdf" \
  -F "caption=Unit 1 notes"

# List your uploads
curl http://localhost:8000/feed -H "Authorization: Bearer $TOKEN"
```

## Project layout

```text
SemesTrack/
├── app/
│   ├── app.py       # API routes
│   ├── db.py        # database models and sessions
│   ├── schemas.py   # request and response shapes
│   ├── users.py     # authentication setup
│   └── images.py    # ImageKit client
├── frontend.py      # Streamlit frontend
├── main.py          # starts the server
└── pyproject.toml   # dependencies
```

## Known limitations

- `sub_name` currently has to be unique across all uploads, so two files can't share the same one. The frontend doesn't send it yet.
- Deleting an upload removes it from the app, but the file stays in ImageKit.
- Password reset and verification emails aren't sent. The reset token is only printed in the server console.
- The setup is meant for local development, not for a public deployment.

## License

[MIT](LICENSE)
