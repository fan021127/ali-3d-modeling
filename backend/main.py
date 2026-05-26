from fastapi import FastAPI, Body, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from design_analyzer import DesignAnalyzer
from model_generator import ModelGenerator
from ai_mesh_generator import ai_generator
import asyncio
import tempfile
import sys
import os

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), 'frontend')
if not os.path.isdir(FRONTEND_DIR):
    FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend')

app = FastAPI(title="3D建模设计工具", description="根据用户想法生成3D模型")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = DesignAnalyzer()
generator = ModelGenerator()

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "ai_configured": ai_generator.is_configured()
    }

@app.post("/api/analyze")
async def analyze_idea(idea: str = Body(..., embed=True)):
    try:
        result = analyzer.analyze_idea(idea)
        return {"success": True, **result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-model")
async def generate_model(design: dict = Body(...)):
    try:
        model_data = generator.generate_model(design)
        return {"success": True, "model": model_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/export-obj")
async def export_obj(design: dict = Body(...)):
    try:
        model_data = generator.generate_model(design)
        import numpy as np
        vertices = np.array(model_data['vertices'])
        faces = np.array(model_data['faces'])
        obj_content = generator.export_obj(vertices, faces)
        return PlainTextResponse(content=obj_content, media_type="text/plain")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/ai/config")
async def ai_config(config: dict = Body(...)):
    key = config.get("api_key", "").strip()
    if not key:
        raise HTTPException(status_code=400, detail="API Key不能为空")
    ai_generator.set_api_key(key)
    return {"success": True, "message": "API Key已配置"}

@app.get("/api/ai/status")
async def ai_status():
    return {"configured": ai_generator.is_configured()}

@app.post("/api/ai/generate")
async def ai_generate(request: dict = Body(...)):
    if not ai_generator.is_configured():
        raise HTTPException(status_code=400, detail="请先配置阿里云百炼 API Key")

    prompt = request.get("prompt", "").strip()
    model = request.get("model", "Tripo/Tripo-P1.0")

    if not prompt:
        raise HTTPException(status_code=400, detail="请输入3D模型描述")

    try:
        result = await ai_generator.create_task(prompt, model)
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        return {"success": True, "task_id": result["task_id"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/ai/progress/{task_id}")
async def ai_progress(task_id: str):
    try:
        result = await ai_generator.get_progress(task_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/ai/download/{task_id}")
async def ai_download(task_id: str, format: str = Query("glb")):
    if not ai_generator.is_configured():
        raise HTTPException(status_code=400, detail="AI未配置")
    
    try:
        progress = await ai_generator.get_progress(task_id)
        if not progress["success"]:
            raise HTTPException(status_code=500, detail=progress.get("error", "查询失败"))
        
        model_urls = progress.get("model_urls", {})
        url = model_urls.get(format) or model_urls.get("glb")

        if not url:
            raise HTTPException(status_code=404, detail=f"未找到{format}格式的模型")
        
        file_path = await ai_generator.download_model(url)
        if not file_path:
            raise HTTPException(status_code=500, detail="模型下载失败")
        
        suffix = os.path.splitext(file_path)[1]
        filename = f"ai_model_{task_id[:8]}{suffix}"
        
        return FileResponse(
            file_path,
            media_type="application/octet-stream",
            filename=filename,
            background=None
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    index_path = os.path.join(FRONTEND_DIR, 'index.html')
    if os.path.exists(index_path):
        with open(index_path, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>3D建模设计工具</h1><p>前端文件未找到</p>", status_code=404)

if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=False), name="frontend")

if __name__ == "__main__":
    import uvicorn
    import webbrowser
    webbrowser.open("http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
