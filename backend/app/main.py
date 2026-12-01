from fastapi import FastAPI

from app.routes import order

app = FastAPI()
app.include_router(order.router)


@app.get("/hello")
def hello_world():
    return {"hello": "world"}
