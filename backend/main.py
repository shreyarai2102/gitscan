from fastapi import FastAPI
from routes.analysis_routes import router as analysis_router
app = FastAPI(
    title="GitScan API",
    description="GitHub Repository Analysis Platform",
    version="1.0.0"
)

app.include_router(analysis_router)

@app.get("/")
def root():
    return {
        "message": "GitScan Backend is running"
    }