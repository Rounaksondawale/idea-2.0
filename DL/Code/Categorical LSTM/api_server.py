from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()

@app.get("/")

def home():

    return {

        "status": "running"
    }

@app.post("/fraud")

async def fraud_alert(data: dict):

    print("\n===================================")

    print("🚨 FRAUD ALERT RECEIVED")

    print("===================================")

    print(data)

    return JSONResponse(

        content={

            "message": "received",

            "success": True
        }
    )