"""Repository pattern for data persistence."""
from typing import Dict, List, Optional
from uuid import UUID

from domain.entities import Channel, ContentAsset, Creator, MetricEvent, RevenueEvent


class InMemoryRepository:
    """In-memory repository for MVP (can be replaced with SQLite later)."""

    def __init__(self):
        self.creators: Dict[UUID, Creator] = {}
        self.channels: Dict[UUID, Channel] = {}
        self.content_assets: Dict[UUID, ContentAsset] = {}
        self.metric_events: List[MetricEvent] = []
        self.revenue_events: List[RevenueEvent] = {}

    # Creator operations
    def create_creator(self, creator: Creator) -> Creator:
        """Create a new creator."""
        self.creators[creator.id] = creator
        return creator

    def get_creator(self, creator_id: UUID) -> Optional[Creator]:
        """Get a creator by ID."""
        return self.creators.get(creator_id)

    # Channel operations
    def create_channel(self, channel: Channel) -> Channel:
        """Create a new channel."""
        self.channels[channel.id] = channel
        return channel

    def get_channel(self, channel_id: UUID) -> Optional[Channel]:
        """Get a channel by ID."""
        return self.channels.get(channel_id)

    def get_channels_by_creator(self, creator_id: UUID) -> List[Channel]:
        """Get all channels for a creator."""
        return [ch for ch in self.channels.values() if ch.creator_id == creator_id]

    # Content operations
    def create_content_asset(self, content: ContentAsset) -> ContentAsset:
        """Create a new content asset."""
        self.content_assets[content.id] = content
        return content

    def get_content_asset(self, content_id: UUID) -> Optional[ContentAsset]:
        """Get a content asset by ID."""
        return self.content_assets.get(content_id)

    def get_content_by_creator(self, creator_id: UUID) -> List[ContentAsset]:
        """Get all content assets for a creator."""
        return [c for c in self.content_assets.values() if c.creator_id == creator_id]

    # Metric operations
    def create_metric_event(self, event: MetricEvent) -> MetricEvent:
        """Create a new metric event."""
        self.metric_events.append(event)
        return event

    def get_metrics_by_channel(self, channel_id: UUID) -> List[MetricEvent]:
        """Get all metric events for a channel."""
        return [m for m in self.metric_events if m.channel_id == channel_id]

    def get_metrics_by_content(self, content_id: UUID) -> List[MetricEvent]:
        """Get all metric events for a content asset."""
        return [m for m in self.metric_events if m.content_id == content_id]

    # Revenue operations
    def create_revenue_event(self, event: RevenueEvent) -> RevenueEvent:
        """Create a new revenue event."""
        if event.channel_id not in self.revenue_events:
            self.revenue_events[event.channel_id] = []
        self.revenue_events[event.channel_id].append(event)
        return event

    def get_revenue_by_channel(self, channel_id: UUID) -> List[RevenueEvent]:
        """Get all revenue events for a channel."""
        return self.revenue_events.get(channel_id, [])

    def get_revenue_by_content(self, content_id: UUID) -> List[RevenueEvent]:
        """Get all revenue events for a content asset."""
        all_revenue = []
        for events in self.revenue_events.values():
            all_revenue.extend([e for e in events if e.content_id == content_id])
        return all_revenue

    def get_all_revenue(self) -> List[RevenueEvent]:
        """Get all revenue events."""
        all_revenue = []
        for events in self.revenue_events.values():
            all_revenue.extend(events)
        return all_revenue
