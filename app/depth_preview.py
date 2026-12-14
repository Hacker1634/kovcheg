"""Loopback-only local model bridge for development and USB-connected previews."""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.api.depth import Attempt, judge

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
origin = "http://127.0.0.1:8012"
app.add_middleware(CORSMiddleware, allow_origins=[origin], allow_methods=["POST"],
                   allow_headers=["X-Depth-Client", "Content-Type"])
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])


@app.post("/api/depth/local")
async def local_preview(attempt: Attempt, request: Request):
    if (not request.client or request.client.host != "127.0.0.1"
            or request.headers.get("origin") not in (None, origin)
            or request.headers.get("x-forwarded-for")
            or request.headers.get("x-depth-client") != "native"):
        raise HTTPException(404)
    return await judge(attempt, "native-preview")
