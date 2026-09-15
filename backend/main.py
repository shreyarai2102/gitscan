from fastapi import FastAPI

app = FastAPI(
    title="GitScan API",
    description="GitHub Repository Analysis Platform",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "GitScan Backend is running"
    }