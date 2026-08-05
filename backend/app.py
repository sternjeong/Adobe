import io
import logging

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from PIL import Image

from backend import recipes
from backend.processor import apply_recipe

logger = logging.getLogger("photo_retouch")

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}
MAX_UPLOAD_BYTES = 30 * 1024 * 1024  # 30MB

app = FastAPI(title="Photo Retouch Service")


@app.get("/api/cases")
def get_cases():
    return recipes.list_cases()


@app.post("/api/apply")
async def apply_case(file: UploadFile = File(...), case_id: str = Form(...)):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail="JPEG/PNG 파일만 지원합니다.")

    recipe = recipes.get_recipe(case_id)
    if recipe is None:
        raise HTTPException(status_code=400, detail=f"알 수 없는 케이스입니다: {case_id}")

    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="파일 용량은 30MB 이하만 지원합니다.")

    try:
        image = Image.open(io.BytesIO(raw))
        image.load()
    except Exception:
        raise HTTPException(status_code=400, detail="이미지 파일을 읽을 수 없습니다.")

    try:
        result = apply_recipe(image, recipe)
    except Exception:
        logger.exception("Failed to apply recipe %s", case_id)
        raise HTTPException(status_code=500, detail="처리 중 오류가 발생했습니다. 다시 시도해주세요.")

    buf = io.BytesIO()
    result.save(buf, format="PNG")
    return Response(content=buf.getvalue(), media_type="image/png")


app.mount("/", StaticFiles(directory="static", html=True), name="static")
