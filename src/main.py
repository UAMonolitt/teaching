from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.screenshots_endpoints import router as screenshots_router
from src.user_endpoints import router as user_router
from src.database import engine
from src.models import Base
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    print('Program start')
    yield
    print('Program end')
        
app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"])

app.include_router(user_router)
app.include_router(screenshots_router)


BASE_PATH = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = BASE_PATH / "screenshots"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

WEB_DIR = Path("web")

app.mount("/screenshots", StaticFiles(directory=SCREENSHOTS_DIR), name="screenshots")
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), "web")


#app.mount("/login", StaticFiles(directory="/home/monolit/.vscode/projects/screenshoter/web/login", html=True), name="login")
#app.mount("/account", StaticFiles(directory="/home/monolit/.vscode/projects/screenshoter/web/account", html=True), name="account")
#app.mount("/icons", StaticFiles(directory="/home/monolit/.vscode/projects/screenshoter/web/icons"), name="icons")
#app.mount("/screenshots", StaticFiles(directory="/home/monolit/.vscode/projects/screenshoter/screenshots"), name="screenshots")
#app.mount("/new-screenshot", StaticFiles(directory="/home/monolit/.vscode/projects/screenshoter/web/new_screenshot", html=True), name="new_screenshot")