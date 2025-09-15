from fastapi import FastAPI, File, UploadFile
from PIL import Image
from io import BytesIO
import os, base64

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello from FixIt4 backend!"}


@app.post("/upload-image/")
async def upload_image(file: UploadFile = File(...)):
    """Simple endpoint to confirm the upload really is an image."""
    contents = await file.read()
    try:
        image = Image.open(BytesIO(contents))
        width, height = image.size
        fmt = image.format
    except Exception:
        return {"error": "Uploaded file is not a valid image."}

    return {
        "filename": file.filename,
        "format": fmt,
        "width": width,
        "height": height,
    }


@app.post("/analyze-image/")
async def analyze_image(file: UploadFile = File(...)):
    """Send the uploaded image to OpenAI Vision and return its description."""
    contents = await file.read()

    try:
        Image.open(BytesIO(contents))
    except Exception:
        return {"error": "Not a valid image."}

    temp_path = "temp_image.jpg"
    with open(temp_path, "wb") as f:
        f.write(contents)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text",
                     "text": "Describe what needs to be repaired or identified in this photo."},
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/jpeg;base64,{base64.b64encode(contents).decode('utf-8')}"}}
                ]
            }
        ]
    )

    os.remove(temp_path)
    return {"ai_description": response.choices[0].message.content}
