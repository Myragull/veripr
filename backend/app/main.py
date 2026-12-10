from fastapi import FastAPI

app = FastAPI(title="VeriPR API")


@app.get("/")
def root():
    return {"name": "VeriPR API", "status": "running"}


@app.get("/health")
def health():
    # Deliberately checks nothing yet: it only proves the server is up.
    # A later task adds a database check here.
    return {"status": "ok"}
