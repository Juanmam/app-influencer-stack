"""FastAPI route definitions."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from uuid import UUID

from api.controllers import (
    ChannelController,
    DashboardController,
    MetricsController,
    RevenueController,
)
from application.services import (
    AttributionService as AppAttributionService,
    GrowthAnalysisService as AppGrowthService,
    RevenueAggregationService as AppRevenueService,
)
from infrastructure.repository import InMemoryRepository

# Initialize repository and services
repository = InMemoryRepository()
growth_service = AppGrowthService(repository)
revenue_service = AppRevenueService(repository)
attribution_service = AppAttributionService(repository)

# Initialize controllers
channel_controller = ChannelController(repository)
metrics_controller = MetricsController(repository, growth_service)
revenue_controller = RevenueController(repository, revenue_service)
dashboard_controller = DashboardController(
    repository, growth_service, revenue_service, attribution_service
)

# Create FastAPI app
app = FastAPI(
    title="Influencer Business Intelligence API",
    description="MVP for cross-platform influencer analytics",
    version="0.1.0",
)


# Pydantic models for request/response
class ChannelCreate(BaseModel):
    platform: str
    handle: str


class ErrorResponse(BaseModel):
    detail: str


# Routes
@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Influencer Business Intelligence API",
        "version": "0.1.0",
        "endpoints": {
            "channels": "/channels/{creator_id}",
            "metrics": "/metrics/{creator_id}",
            "revenue": "/revenue/{creator_id}",
            "dashboard": "/dashboard/summary/{creator_id}",
            "seed": "POST /seed (creates sample data)",
        },
    }


@app.get("/channels/{creator_id}", response_model=dict)
def get_channels(creator_id: str):
    """Get all channels for a creator."""
    try:
        creator_uuid = UUID(creator_id)
        return {"channels": channel_controller.get_channels(creator_uuid)}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid creator_id format")


@app.post("/channels/{creator_id}", response_model=dict)
def create_channel(creator_id: str, channel_data: ChannelCreate):
    """Create a new channel for a creator."""
    try:
        creator_uuid = UUID(creator_id)
        channel = channel_controller.create_channel(
            creator_uuid, channel_data.platform, channel_data.handle
        )
        return {"channel": channel}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/metrics/{creator_id}", response_model=dict)
def get_metrics(creator_id: str):
    """Get metrics for all channels of a creator."""
    try:
        creator_uuid = UUID(creator_id)
        return metrics_controller.get_metrics(creator_uuid)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid creator_id format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/revenue/{creator_id}", response_model=dict)
def get_revenue(creator_id: str):
    """Get revenue data for a creator."""
    try:
        creator_uuid = UUID(creator_id)
        return revenue_controller.get_revenue(creator_uuid)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid creator_id format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/dashboard/summary/{creator_id}", response_model=dict)
def get_dashboard_summary(creator_id: str):
    """Get comprehensive dashboard summary."""
    try:
        creator_uuid = UUID(creator_id)
        return dashboard_controller.get_dashboard_summary(creator_uuid)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid creator_id format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post("/seed", response_model=dict)
def seed_sample_data():
    """Seed the repository with sample data for testing."""
    from seed_data import seed_data
    
    try:
        creator_id = seed_data(repository)
        return {
            "message": "Sample data seeded successfully",
            "creator_id": str(creator_id),
            "note": "Use this creator_id for testing endpoints",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error seeding data: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
