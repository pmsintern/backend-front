import uvicorn, time


if __name__ == "__main__":
    time.sleep(15)
    uvicorn.run('app.main:app', host="localhost", port=8000, reload=True, reload_excludes="versions/*.*", timeout_keep_alive= 200)
