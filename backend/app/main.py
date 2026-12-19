from fastapi import FastAPI

app = FastAPI(title="BookNest API", description="REST API for managing books and authors", version="1.0.0")

@app.get("/")
def read_root():
    return {"message": "BookNest API is running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
