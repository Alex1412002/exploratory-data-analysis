from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .endpoints.mining_api import router as mining_router
from .endpoints.preprocessing_api import router as preprocessing_router
from .endpoints.sampling_api import router as sampling_router

app = FastAPI(title="EDA Mining API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# register routes
app.include_router(preprocessing_router)
app.include_router(mining_router)
app.include_router(sampling_router)


@app.get("/")
async def root():
    """
    API entrypoint
    """
    return {"message": "EDA Mining API", "version": "1.0.0", "status": "running"}


@app.get("/health")
async def health_check():
    """
    Backend state endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "EDA Mining API",
    }
