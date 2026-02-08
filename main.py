"""Main entry point for the Influencer Business Intelligence API."""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("api.routes:app", host="0.0.0.0", port=8000, reload=True)
