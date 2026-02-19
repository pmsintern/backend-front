# from fastapi import FastAPI, Request
# from starlette.middleware.cors import CORSMiddleware
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates

# from app.api.api_v1.api import api_router
# from app.core.config import settings

# from app.core.cron import background_cron

# app = FastAPI(
#     title=settings.PROJECT_NAME, openapi_url=f"{settings.API_V1_STR}/miles/openapi.json",
#     openapi_tags=settings.TAGS_METADATA, docs_url=f"{settings.API_V1_STR}/miles/docs"
# )

# # Set all CORS enabled origins
# if settings.BACKEND_CORS_ORIGINS:
#     app.add_middleware(
#         CORSMiddleware,
#         allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
#         allow_credentials=True,
#         allow_methods=["*"],
#         allow_headers=["*"],
#     )

# @app.get(f"{settings.API_V1_STR}/miles/", tags= ["Homepage"])
# async def homepage(request: Request):
#     print(request.base_url)
#     html_content = f"""
#     <html>
#         <head>
#             <link rel="shortcut icon" href="https://fastapi.tiangolo.com/img/favicon.png">
#             <title>Miles App</title>
#         </head>
#         <body>
#             <h1>Miles App</h1>
#             <p>This is the app homepage! Please go on below mentioned link for available APIs.</p>
#             <a href="/api/v1/miles/docs">Swagger Documentation.</a>
#         </body>
#     </html>
#     """

#     return HTMLResponse(content=html_content, status_code=200)

# app.include_router(api_router, prefix=settings.API_V1_STR)

# @app.on_event("startup")
# def startup():
#     # Start the scheduled task scheduler
#     sched = background_cron()
#     sched.start()
#     if sched.running:
#         print("Running Scheduler")

 ###############################################################


from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from starlette.middleware.cors import CORSMiddleware
import uvicorn

from app.api.api_v1.api import api_router
from app.core.config import settings
from app.core.cron import background_cron

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/miles/openapi.json",
    openapi_tags=settings.TAGS_METADATA,
    docs_url=f"{settings.API_V1_STR}/miles/docs"
)

# Allow all origins (change in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Templates folder
templates = Jinja2Templates(directory="templates")


# ✅ Serve your HTML page
@app.get("/", response_class=HTMLResponse)
async def serve_frontend(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# ✅ Include your API routes
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.on_event("startup")
def startup():
    sched = background_cron()
    sched.start()
    if sched.running:
        print("Running Scheduler")


# ✅ Run directly with python main.py
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)






