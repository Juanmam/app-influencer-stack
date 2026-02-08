"""Application services containing business logic."""
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from domain.channel_strategy import ChannelFactory
from domain.entities import (
    Channel,
    ChannelMetrics,
    ChannelRole,
    ContentType,
    Creator,
    MetricEvent,
    MetricEventType,
    RevenueEvent,
    RevenueType,
)
from infrastructure.platform_adapters import AdapterFactory
from infrastructure.repository import InMemoryRepository


class GrowthAnalysisService:
    """Service for analyzing growth patterns across channels."""

    def __init__(self, repository: InMemoryRepository):
        self.repository = repository

    def get_growth_by_channel(self, creator_id: UUID) -> Dict[UUID, Dict]:
        """Get follower growth data for all channels of a creator."""
        channels = self.repository.get_channels_by_creator(creator_id)
        growth_data = {}

        for channel in channels:
            adapter = AdapterFactory.create_adapter(channel.platform)
            strategy = ChannelFactory.create_strategy(
                channel.platform, channel.id, adapter
            )
            metrics = strategy.fetch_metrics()

            # Get historical metric events
            metric_events = self.repository.get_metrics_by_channel(channel.id)
            follower_events = [
                m for m in metric_events
                if m.event_type == MetricEventType.FOLLOWERS_DELTA
            ]

            # Calculate growth trend
            growth_rate = self._calculate_growth_rate(follower_events)

            growth_data[channel.id] = {
                "channel_id": str(channel.id),
                "platform": channel.platform,
                "current_followers": metrics.followers,
                "growth_rate": growth_rate,
                "engagement_rate": metrics.engagement_rate,
                "role": strategy.channel_role().value,
            }

        return growth_data

    def detect_growth_spikes(
        self, channel_id: UUID, window_hours: int = 24
    ) -> List[Dict]:
        """Detect significant growth spikes in a channel."""
        metric_events = self.repository.get_metrics_by_channel(channel_id)
        follower_events = [
            m for m in metric_events
            if m.event_type == MetricEventType.FOLLOWERS_DELTA
        ]

        if len(follower_events) < 2:
            return []

        spikes = []
        sorted_events = sorted(follower_events, key=lambda x: x.timestamp)

        for i in range(1, len(sorted_events)):
            prev_value = sorted_events[i - 1].value
            curr_value = sorted_events[i].value
            time_diff = (
                sorted_events[i].timestamp - sorted_events[i - 1].timestamp
            ).total_seconds() / 3600

            if time_diff <= window_hours:
                growth = curr_value - prev_value
                growth_percentage = (growth / prev_value * 100) if prev_value > 0 else 0

                # Consider it a spike if growth > 10%
                if growth_percentage > 10:
                    spikes.append({
                        "timestamp": sorted_events[i].timestamp.isoformat(),
                        "growth": growth,
                        "growth_percentage": growth_percentage,
                        "previous_value": prev_value,
                        "new_value": curr_value,
                    })

        return spikes

    def correlate_growth_across_channels(
        self, creator_id: UUID, time_window_hours: int = 48
    ) -> List[Dict]:
        """Correlate growth spikes across channels using simple heuristics."""
        channels = self.repository.get_channels_by_creator(creator_id)
        correlations = []

        # Get all growth events
        all_growth_events = []
        for channel in channels:
            metric_events = self.repository.get_metrics_by_channel(channel.id)
            follower_events = [
                m for m in metric_events
                if m.event_type == MetricEventType.FOLLOWERS_DELTA
            ]
            for event in follower_events:
                all_growth_events.append((channel, event))

        # Sort by timestamp
        all_growth_events.sort(key=lambda x: x[1].timestamp)

        # Find correlations within time window
        for i, (channel_a, event_a) in enumerate(all_growth_events):
            for j, (channel_b, event_b) in enumerate(all_growth_events[i + 1:], i + 1):
                time_diff = (event_b.timestamp - event_a.timestamp).total_seconds() / 3600

                if 0 < time_diff <= time_window_hours:
                    # Check if both are growth events
                    if event_a.value > 0 and event_b.value > 0:
                        correlations.append({
                            "source_channel": {
                                "id": str(channel_a.id),
                                "platform": channel_a.platform,
                            },
                            "target_channel": {
                                "id": str(channel_b.id),
                                "platform": channel_b.platform,
                            },
                            "time_difference_hours": time_diff,
                            "source_growth": event_a.value,
                            "target_growth": event_b.value,
                            "timestamp": event_a.timestamp.isoformat(),
                        })

        return correlations

    def _calculate_growth_rate(self, events: List[MetricEvent]) -> float:
        """Calculate average growth rate from metric events."""
        if len(events) < 2:
            return 0.0

        sorted_events = sorted(events, key=lambda x: x.timestamp)
        total_growth = sum(
            sorted_events[i].value - sorted_events[i - 1].value
            for i in range(1, len(sorted_events))
        )
        return total_growth / len(sorted_events) if sorted_events else 0.0


class RevenueAggregationService:
    """Service for aggregating revenue data."""

    def __init__(self, repository: InMemoryRepository):
        self.repository = repository

    def get_revenue_by_channel(self, creator_id: UUID) -> Dict[UUID, Dict]:
        """Get total revenue aggregated by channel."""
        channels = self.repository.get_channels_by_creator(creator_id)
        revenue_by_channel = {}

        for channel in channels:
            adapter = AdapterFactory.create_adapter(channel.platform)
            strategy = ChannelFactory.create_strategy(
                channel.platform, channel.id, adapter
            )
            revenue_events = strategy.fetch_revenue()

            # Store events in repository
            for event in revenue_events:
                self.repository.create_revenue_event(event)

            # Aggregate revenue
            total_revenue = sum(e.amount for e in revenue_events)
            revenue_by_type = defaultdict(float)
            for event in revenue_events:
                revenue_by_type[event.revenue_type.value] += event.amount

            revenue_by_channel[channel.id] = {
                "channel_id": str(channel.id),
                "platform": channel.platform,
                "total_revenue": total_revenue,
                "currency": revenue_events[0].currency if revenue_events else "USD",
                "revenue_by_type": dict(revenue_by_type),
                "event_count": len(revenue_events),
            }

        return revenue_by_channel

    def get_revenue_by_content_type(
        self, creator_id: UUID
    ) -> Dict[ContentType, Dict]:
        """Get revenue aggregated by content type."""
        content_assets = self.repository.get_content_by_creator(creator_id)
        revenue_by_type = defaultdict(lambda: {"total": 0.0, "count": 0})

        for content in content_assets:
            revenue_events = self.repository.get_revenue_by_content(content.id)
            total = sum(e.amount for e in revenue_events)
            revenue_by_type[content.type]["total"] += total
            revenue_by_type[content.type]["count"] += len(revenue_events)

        return {
            content_type: {
                "content_type": content_type.value,
                "total_revenue": data["total"],
                "event_count": data["count"],
            }
            for content_type, data in revenue_by_type.items()
        }

    def get_revenue_over_time(
        self, creator_id: UUID, days: int = 30
    ) -> List[Dict]:
        """Get revenue aggregated over time periods."""
        channels = self.repository.get_channels_by_creator(creator_id)
        all_revenue = []

        for channel in channels:
            revenue_events = self.repository.get_revenue_by_channel(channel.id)
            all_revenue.extend(revenue_events)

        # Group by day
        revenue_by_day = defaultdict(float)
        cutoff_date = datetime.now() - timedelta(days=days)

        for event in all_revenue:
            if event.timestamp >= cutoff_date:
                day_key = event.timestamp.date().isoformat()
                revenue_by_day[day_key] += event.amount

        return [
            {"date": date, "revenue": revenue}
            for date, revenue in sorted(revenue_by_day.items())
        ]


class AttributionService:
    """Service for attributing revenue to content and channels (v0)."""

    def __init__(self, repository: InMemoryRepository):
        self.repository = repository

    def attribute_revenue_to_content(
        self, creator_id: UUID, time_window_hours: int = 24
    ) -> List[Dict]:
        """Attribute revenue events to content using time-window correlation."""
        content_assets = self.repository.get_content_by_creator(creator_id)
        attributions = []

        for content in content_assets:
            # Get metric events for this content
            metric_events = self.repository.get_metrics_by_content(content.id)
            if not metric_events:
                continue

            # Get revenue events from channels where this content was published
            revenue_events = []
            for channel_id in content.channels_published_to:
                channel_revenue = self.repository.get_revenue_by_channel(channel_id)
                revenue_events.extend(channel_revenue)

            # Find revenue within time window of content metrics
            for metric_event in metric_events:
                for revenue_event in revenue_events:
                    time_diff = abs(
                        (revenue_event.timestamp - metric_event.timestamp).total_seconds()
                        / 3600
                    )

                    if time_diff <= time_window_hours:
                        attributions.append({
                            "content_id": str(content.id),
                            "content_type": content.type.value,
                            "revenue_event_id": str(revenue_event.id),
                            "revenue_amount": revenue_event.amount,
                            "channel_id": str(revenue_event.channel_id),
                            "time_difference_hours": time_diff,
                            "attribution_confidence": "medium",  # v0: simple heuristic
                        })

        return attributions

    def attribute_cross_platform_growth(
        self, creator_id: UUID, time_window_hours: int = 48
    ) -> List[Dict]:
        """Attribute growth in one channel to activity in another."""
        channels = self.repository.get_channels_by_creator(creator_id)
        attributions = []

        # Get all metric events grouped by channel
        channel_events = {}
        for channel in channels:
            events = self.repository.get_metrics_by_channel(channel.id)
            channel_events[channel.id] = events

        # Find correlations
        channel_list = list(channels)
        for i, source_channel in enumerate(channel_list):
            for target_channel in channel_list[i + 1:]:
                source_events = channel_events[source_channel.id]
                target_events = channel_events[target_channel.id]

                for source_event in source_events:
                    for target_event in target_events:
                        time_diff = (
                            target_event.timestamp - source_event.timestamp
                        ).total_seconds() / 3600

                        # If target growth happens after source activity within window
                        if 0 < time_diff <= time_window_hours:
                            if source_event.value > 0 and target_event.value > 0:
                                attributions.append({
                                    "source_channel": {
                                        "id": str(source_channel.id),
                                        "platform": source_channel.platform,
                                    },
                                    "target_channel": {
                                        "id": str(target_channel.id),
                                        "platform": target_channel.platform,
                                    },
                                    "source_metric": {
                                        "type": source_event.event_type.value,
                                        "value": source_event.value,
                                    },
                                    "target_metric": {
                                        "type": target_event.event_type.value,
                                        "value": target_event.value,
                                    },
                                    "time_difference_hours": time_diff,
                                    "attribution_confidence": "low",  # v0: directional only
                                })

        return attributions

    def get_funnel_data(self, creator_id: UUID) -> Dict:
        """Get simple funnel data showing source → destination flow."""
        channels = self.repository.get_channels_by_creator(creator_id)
        funnel_data = {
            "discovery_channels": [],
            "monetization_channels": [],
            "cross_platform_flows": [],
        }

        for channel in channels:
            adapter = AdapterFactory.create_adapter(channel.platform)
            strategy = ChannelFactory.create_strategy(
                channel.platform, channel.id, adapter
            )
            role = strategy.channel_role()

            channel_info = {
                "id": str(channel.id),
                "platform": channel.platform,
                "handle": channel.handle,
            }

            if role == ChannelRole.DISCOVERY:
                funnel_data["discovery_channels"].append(channel_info)
            elif role == ChannelRole.MONETIZATION:
                funnel_data["monetization_channels"].append(channel_info)

        # Get cross-platform attributions
        attributions = self.attribute_cross_platform_growth(creator_id)
        funnel_data["cross_platform_flows"] = attributions[:10]  # Limit to top 10

        return funnel_data
