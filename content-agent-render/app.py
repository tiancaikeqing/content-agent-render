from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from agent import ContentAgent
from storage import ensure_storage, get_all_results, save_result

app = FastAPI(title="Content Agent MVP")
templates = Jinja2Templates(directory="templates")
agent = ContentAgent()

ensure_storage()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/api/results")
async def api_results():
    return JSONResponse(content=get_all_results())


@app.post("/api/generate")
async def api_generate(request: Request):
    try:
        body = await request.json()
        topic = (body.get("topic") or "").strip()
        audience = (body.get("audience") or "泛互联网用户").strip()
        tone = (body.get("tone") or "专业、清晰、可信").strip()
        platform_focus = (body.get("platform_focus") or "小红书、公众号、短视频").strip()

        if not topic:
            return JSONResponse(
                status_code=400,
                content={"error": "topic 不能为空"}
            )

        result = agent.run(
            topic=topic,
            audience=audience,
            tone=tone,
            platform_focus=platform_focus,
        )

        saved = save_result(result)
        return JSONResponse(content=saved)

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"生成失败: {str(e)}"}
        )
