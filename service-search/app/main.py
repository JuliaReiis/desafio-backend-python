from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.dependencies import set_search_engine
from app.infrastructure.search_engine import BooleanSearchEngine
from app.infrastructure.repositories.document_repository_impl import InMemoryDocumentRepository
from app.api.v1.router import api_router


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.on_event("startup")
async def startup_event():
    """Initialize search engine and load documents on startup."""
    repository = InMemoryDocumentRepository()
    await repository.load_from_file(settings.DATASET_PATH)
    
    documents = await repository.get_all()
    
    search_engine = BooleanSearchEngine()
    search_engine.index_documents(documents)
    
    set_search_engine(search_engine)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "search"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

