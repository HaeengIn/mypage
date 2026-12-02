import json
from typing import Any

import aiofiles
from auto_template import setup_templates
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from routers.adofai import adofai_router
from routers.license import license_router

app: FastAPI = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

templates: Jinja2Templates = setup_templates(directory="templates")


@app.middleware("http")
async def add_link_header(request, call_next):
    response = await call_next(request)
    if request.url.path == "/":
        response.headers["Link"] = (
            '<https://haeengin.com/sitemap.xml>; rel="sitemap", '
            '<https://haeengin.com/openapi.json>; rel="describedby", '
            '<https://haeengin.com/docs>; rel="service-doc"'
        )
    return response


@app.middleware("http")
async def strip_trailing_slash(request: Request, call_next):
    path = request.scope["path"]
    if path != "/" and path.endswith("/"):
        request.scope["path"] = path.rstrip("/")
    response = await call_next(request)
    return response


@app.get("/")
async def index(request: Request) -> HTMLResponse:
    title: str = "NaGNae - Official website of HaeengIn"
    h1: str = "NaGNae"
    h3: str = "Official website of HaeengIn"

    context: dict[str, str] = {
        "title": title,
        "h1": h1,
        "h3": h3,
    }

    return templates.TemplateResponse(
        request=request,
        context=context,
        name="index.html",
    )


@app.get("/about")
async def about(request: Request) -> HTMLResponse:
    async with aiofiles.open("static/db/data.json", "r", encoding="utf-8") as f:
        data: dict = json.loads(await f.read())
        data: dict = data["about"].values()

        title: str = "About - NaGNae"
        h1: str = "Introducing HaeengIn"
        h3: str = "ADOFAI Amatuer Charter<br>FastAPI & Python Developer"

        css_file = "about"

        context: dict[str, Any] = {
            "title": title,
            "h1": h1,
            "h3": h3,
            "items": data,
            "css_file": css_file,
        }

        return templates.TemplateResponse(
            request=request,
            context=context,
            name="about.html",
        )


@app.get("/help/dollimpan")
async def dollimpan(request: Request) -> HTMLResponse:
    title: str = "돌림판 - 도움말"
    h1: str = title

    context: dict[str, str] = {
        "title": title,
        "h1": h1,
    }

    return templates.TemplateResponse(
        request=request,
        context=context,
        name="help/dollimpan.html",
    )


@app.get("/robots.txt")
async def robots(request: Request) -> FileResponse:
    return FileResponse("./robots.txt")


@app.get("/sitemap.xml")
async def sitemap(request: Request) -> FileResponse:
    return FileResponse("./sitemap.xml")


app.include_router(license_router)
app.include_router(adofai_router)
