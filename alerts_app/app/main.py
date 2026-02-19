import uvicorn
from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.api.api_v1.api import api_router
from app.core.config import settings
# from fastapi.staticfiles import StaticFiles

from app.core.cron import background_cron

app = FastAPI(
    title=settings.PROJECT_NAME, openapi_url=f"{settings.API_V1_STR}/alerts/openapi.json",
    openapi_tags=settings.TAGS_METADATA, docs_url=f"{settings.API_V1_STR}/alerts/docs"
)

# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get(f"{settings.API_V1_STR}/alerts/", tags= ["Homepage"])
async def homepage(request: Request):
    print(request.base_url)
    html_content = f"""
    <html>
        <head>
            <link rel="shortcut icon" href="https://fastapi.tiangolo.com/img/favicon.png">
            <title>Alerts App</title>
        </head>
        <body>
            <h1>Alerts App</h1>
            <p>This is the app homepage! Please go on below mentioned link for available APIs.</p>
            <a href="/api/v1/alerts/docs">Swagger Documentation.</a>
        </body>
    </html>
    """

    return HTMLResponse(content=html_content, status_code=200)
    # return {"note": "This is the app homepage! Please go on below mentioned link for available APIs.",
    #         "link": request.url._url}

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.on_event("startup")
def startup():
    # Start the scheduled task scheduler
    sched = background_cron()
    sched.start()
    if sched.running:
        print("Running Scheduler")

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
