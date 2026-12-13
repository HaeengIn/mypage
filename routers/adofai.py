import json
from typing import Any

import aiofiles
from auto_template import setup_templates
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

adofai_router: APIRouter = APIRouter(prefix="/adofai")

templates: Jinja2Templates = setup_templates(directory="templates")

with open("static/db/data.json", "r", encoding="utf-8") as f:
    data = json.load(f)
    data = list(data["adofai"].values())


@adofai_router.get("")
async def index(request: Request) -> HTMLResponse:
    title = "ADOFAI - NaGNae"
    h1 = 'A Dance of <span class="fire">Fire</span> and <span class="ice">Ice</span>'

    css_file = "adofai/index"

    context: dict[str, str] = {
        "title": title,
        "h1": h1,
        "repo_link": "https://github.com/HaeengIn/Adofai-Custom-Creates",
        "css_file": css_file,
    }

    return templates.TemplateResponse(
        request=request,
        context=context,
        name="adofai/index.html",
    )


@adofai_router.get("/custom")
async def custom(request: Request) -> HTMLResponse:
    title: str = "커스텀 레벨 다운로드 - NaGNae"
    h1: str = "커스텀 레벨 다운로드"
    h3: str = "아래의 모든 레벨들의 저작권은 저(HaeengIn)과 공동작업자에게 있습니다."

    context: dict[str, Any] = {
        "title": title,
        "h1": h1,
        "h3": h3,
        "items": data,
    }

    return templates.TemplateResponse(
        request=request,
        context=context,
        name="adofai/custom.html",
    )


@adofai_router.get("/custom/download/{downloads}")
async def custom_download(request: Request, downloads: str) -> RedirectResponse:
    AVAILABLE_DOWNLOADS: list[str] = [
        "dreamy-express",
        "kokushimusou",
        "sonic-blaster",
        "outlaws",
        "jellyfish-gazing-up-at-the-moon",
        "disintegrate-of-eden",
        "true-home-true-world",
    ]
    if downloads in AVAILABLE_DOWNLOADS:
        async with aiofiles.open("static/db/data.json", "r", encoding="utf-8") as f:
            data = json.loads(await f.read())
            data = data["adofai"]

        item = data.get(downloads)

        return RedirectResponse(item["download"])
    else:
        raise HTTPException(
            status_code=404,
            detail="Custom level not found.",
        )
