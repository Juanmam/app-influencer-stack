"""API controllers for REST endpoints."""
from typing import Dict, List
from uuid import UUID

from application.services import (
    AttributionService as AppAttributionService,
    GrowthAnalysisService as AppGrowthService,
    RevenueAggregationService as AppRevenueService,
)
from domain.entities import Channel, ContentAsset, Creator, ContentType
from infrastructure.repository import InMemoryRepository


class ChannelController:
    """Controller for channel-related endpoints."""

    def __init__(self, repository: InMemoryRepository):
        self.repository = repository

    def get_channels(self, creator_id: UUID) -> List[Dict]:
        """Get all channels for a creator."""
        channels = self.repository.get_channels_by_creator(creator_id)
        return [
            {
                "id": str(ch.id),
                "platform": ch.platform,
                "handle": ch.handle,
                "created_at": ch.created_at.isoformat(),
            }
            for ch in channels
        ]

    def create_channel(
        self, creator_id: UUID, platform: str, handle: str
    ) -> Dict:
        """Create a new channel."""
        from uuid import uuid4
        from datetime import datetime

        channel = Channel(
            id=uuid4(),
            creator_id=creator_id,
            platform=platform,
            handle=handle,
            created_at=datetime.now(),
        )
        created = self.repository.create_channel(channel)
        return {
            "id": str(created.id),
            "platform": created.platform,
            "handle": created.handle,
            "created_at": created.created_at.isoformat(),
        }


class MetricsController:
    """Controller for metrics-related endpoints."""

    def __init__(
        self,
        repository: InMemoryRepository,
        growth_service: AppGrowthService,
    ):
        self.repository = repository
        self.growth_service = growth_service

    def get_metrics(self, creator_id: UUID) -> Dict:
        """Get metrics for all channels of a creator."""
        growth_data = self.growth_service.get_growth_by_channel(creator_id)
        spikes = {}

        for channel_id in growth_data.keys():
            # channel_id is already a UUID object, not a string
            channel_spikes = self.growth_service.detect_growth_spikes(channel_id)
            if channel_spikes:
                spikes[str(channel_id)] = channel_spikes

        correlations = self.growth_service.correlate_growth_across_channels(
            creator_id
        )

        # Convert UUID keys to strings for JSON serialization
        growth_data_serialized = {
            str(k): v for k, v in growth_data.items()
        }

        return {
            "growth_by_channel": growth_data_serialized,
            "growth_spikes": spikes,
            "cross_channel_correlations": correlations,
        }


class RevenueController:
    """Controller for revenue-related endpoints."""

    def __init__(
        self,
        repository: InMemoryRepository,
        revenue_service: AppRevenueService,
    ):
        self.repository = repository
        self.revenue_service = revenue_service

    def get_revenue(self, creator_id: UUID) -> Dict:
        """Get revenue data for a creator."""
        by_channel = self.revenue_service.get_revenue_by_channel(creator_id)
        by_content_type = self.revenue_service.get_revenue_by_content_type(
            creator_id
        )
        over_time = self.revenue_service.get_revenue_over_time(creator_id)

        # Convert UUID keys to strings for JSON serialization
        by_channel_serialized = {
            str(k): v for k, v in by_channel.items()
        }

        return {
            "revenue_by_channel": by_channel_serialized,
            "revenue_by_content_type": by_content_type,
            "revenue_over_time": over_time,
        }


class DashboardController:
    """Controller for dashboard summary endpoint."""

    def __init__(
        self,
        repository: InMemoryRepository,
        growth_service: AppGrowthService,
        revenue_service: AppRevenueService,
        attribution_service: AppAttributionService,
    ):
        self.repository = repository
        self.growth_service = growth_service
        self.revenue_service = revenue_service
        self.attribution_service = attribution_service

    def get_dashboard_summary(self, creator_id: UUID) -> Dict:
        """Get comprehensive dashboard summary."""
        # Get channels
        channels = self.repository.get_channels_by_creator(creator_id)

        # Get followers by channel
        growth_data = self.growth_service.get_growth_by_channel(creator_id)
        followers_by_channel = {
            str(channel_id): data["current_followers"]
            for channel_id, data in growth_data.items()
        }

        # Get revenue by channel
        revenue_data = self.revenue_service.get_revenue_by_channel(creator_id)
        revenue_by_channel = {
            str(channel_id): data["total_revenue"]
            for channel_id, data in revenue_data.items()
        }

        # Get funnel data
        funnel_data = self.attribution_service.get_funnel_data(creator_id)

        return {
            "creator_id": str(creator_id),
            "followers_by_channel": followers_by_channel,
            "revenue_by_channel": revenue_by_channel,
            "funnel_data": funnel_data,
            "summary": {
                "total_followers": sum(followers_by_channel.values()),
                "total_revenue": sum(revenue_by_channel.values()),
                "channel_count": len(channels),
            },
        }
