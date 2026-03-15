from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from app.routes import router

app = FastAPI(
    title="ChintakAI Backend",
    description="Cognitive AI Companion Engine",
    version="1.0"
)

app.include_router(router)
app.mount("/characters", StaticFiles(directory="characters"), name="characters")


@app.get("/", response_class=HTMLResponse)
def root():

    html = """
    <html>
    <head>
        <title>ChintakAI Backend</title>
        <style>
        body{
            background:#0f172a;
            color:white;
            font-family:Arial;
            text-align:center;
            padding-top:120px;
        }
        img{
            width:220px;
            margin-bottom:20px;
        }
        h1{
            font-size:40px;
            margin-bottom:10px;
        }
        p{
            color:#94a3b8;
        }
        </style>
    </head>

    <body>

        <img src="https://cdn-icons-png.flaticon.com/512/4712/4712109.png">

        <h1>ChintakAI Backend</h1>
        <p>Cognitive Companion Engine Running</p>
    </body>
    </html>
    """

    return html