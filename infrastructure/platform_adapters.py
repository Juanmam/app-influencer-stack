"""Platform API Adapters - abstract external platform integrations."""
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import List
from uuid import UUID, uuid4

from domain.entities import ChannelMetrics, MetricEventType, RevenueEvent, RevenueType


class PlatformAPIAdapter(ABC):
    """Abstract adapter for platform APIs."""

    @abstractmethod
    def get_metrics(self, channel_id: UUID) -> ChannelMetrics:
        """Get current metrics for a channel."""
        pass

    @abstractmethod
    def get_revenue(self, channel_id: UUID) -> List[RevenueEvent]:
        """Get revenue events for a channel."""
        pass


class TikTokAPIAdapter(PlatformAPIAdapter):
    """Mock adapter for TikTok API."""

    def get_metrics(self, channel_id: UUID) -> ChannelMetrics:
        """Return mocked TikTok metrics."""
        # Simulate growth over time based on channel_id hash
        base_followers = 50000 + (hash(str(channel_id)) % 100000)
        growth_factor = 1.1  # 10% growth
        followers = int(base_followers * growth_factor)
        
        return ChannelMetrics(
            channel_id=channel_id,
            followers=followers,
            views=followers * 10,  # Average 10 views per follower
            engagement_rate=0.08,  # 8% engagement rate
            timestamp=datetime.now()
        )

    def get_revenue(self, channel_id: UUID) -> List[RevenueEvent]:
        """Return mocked TikTok revenue (primarily ad revenue)."""
        events = []
        now = datetime.now()
        
        # Generate some ad revenue events over the past 30 days
        for i in range(5):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=150.0 + (hash(str(channel_id) + str(i)) % 200),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.AD_REVENUE,
                timestamp=now - timedelta(days=i * 6)
            ))
        
        return events


class InstagramAPIAdapter(PlatformAPIAdapter):
    """Mock adapter for Instagram API."""

    def get_metrics(self, channel_id: UUID) -> ChannelMetrics:
        """Return mocked Instagram metrics."""
        base_followers = 30000 + (hash(str(channel_id)) % 80000)
        growth_factor = 1.05
        followers = int(base_followers * growth_factor)
        
        return ChannelMetrics(
            channel_id=channel_id,
            followers=followers,
            views=followers * 8,
            engagement_rate=0.12,  # Higher engagement on Instagram
            timestamp=datetime.now()
        )

    def get_revenue(self, channel_id: UUID) -> List[RevenueEvent]:
        """Return mocked Instagram revenue (sponsorships and ad revenue)."""
        events = []
        now = datetime.now()
        
        # Sponsorship deals
        for i in range(3):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=500.0 + (hash(str(channel_id) + "sponsor" + str(i)) % 1000),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.SPONSOR,
                timestamp=now - timedelta(days=i * 10)
            ))
        
        # Ad revenue
        for i in range(4):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=80.0 + (hash(str(channel_id) + "ad" + str(i)) % 120),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.AD_REVENUE,
                timestamp=now - timedelta(days=i * 7)
            ))
        
        return events


class TwitchAPIAdapter(PlatformAPIAdapter):
    """Mock adapter for Twitch API."""

    def get_metrics(self, channel_id: UUID) -> ChannelMetrics:
        """Return mocked Twitch metrics."""
        base_followers = 10000 + (hash(str(channel_id)) % 20000)
        growth_factor = 1.15  # Faster growth
        followers = int(base_followers * growth_factor)
        
        return ChannelMetrics(
            channel_id=channel_id,
            followers=followers,
            views=followers * 50,  # Twitch has high view counts
            engagement_rate=0.15,  # High engagement for live content
            timestamp=datetime.now()
        )

    def get_revenue(self, channel_id: UUID) -> List[RevenueEvent]:
        """Return mocked Twitch revenue (subs, tips, ad revenue)."""
        events = []
        now = datetime.now()
        
        # Subscriptions
        for i in range(10):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=4.99 + (hash(str(channel_id) + "sub" + str(i)) % 5),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.SUB,
                timestamp=now - timedelta(days=i * 2)
            ))
        
        # Tips/donations
        for i in range(8):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=10.0 + (hash(str(channel_id) + "tip" + str(i)) % 50),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.TIP,
                timestamp=now - timedelta(days=i * 3)
            ))
        
        # Ad revenue
        for i in range(5):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=25.0 + (hash(str(channel_id) + "ad" + str(i)) % 75),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.AD_REVENUE,
                timestamp=now - timedelta(days=i * 4)
            ))
        
        return events


class OnlyFansAPIAdapter(PlatformAPIAdapter):
    """Mock adapter for OnlyFans API."""

    def get_metrics(self, channel_id: UUID) -> ChannelMetrics:
        """Return mocked OnlyFans metrics."""
        base_followers = 5000 + (hash(str(channel_id)) % 15000)
        growth_factor = 1.08
        followers = int(base_followers * growth_factor)
        
        return ChannelMetrics(
            channel_id=channel_id,
            followers=followers,
            views=followers * 3,  # Lower view counts but high value
            engagement_rate=0.25,  # Very high engagement (paying subscribers)
            timestamp=datetime.now()
        )

    def get_revenue(self, channel_id: UUID) -> List[RevenueEvent]:
        """Return mocked OnlyFans revenue (subscriptions and tips)."""
        events = []
        now = datetime.now()
        
        # Monthly subscriptions
        for i in range(15):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=9.99 + (hash(str(channel_id) + "sub" + str(i)) % 20),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.SUB,
                timestamp=now - timedelta(days=i * 2)
            ))
        
        # Tips
        for i in range(12):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=5.0 + (hash(str(channel_id) + "tip" + str(i)) % 100),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.TIP,
                timestamp=now - timedelta(days=i * 2.5)
            ))
        
        # Payouts (aggregated)
        for i in range(3):
            events.append(RevenueEvent(
                id=uuid4(),
                amount=500.0 + (hash(str(channel_id) + "payout" + str(i)) % 2000),
                currency="USD",
                channel_id=channel_id,
                revenue_type=RevenueType.PAYOUT,
                timestamp=now - timedelta(days=i * 10)
            ))
        
        return events


class AdapterFactory:
    """Factory for creating platform adapters."""

    _adapters = {
        "tiktok": TikTokAPIAdapter,
        "instagram": InstagramAPIAdapter,
        "twitch": TwitchAPIAdapter,
        "onlyfans": OnlyFansAPIAdapter,
    }

    @classmethod
    def create_adapter(cls, platform: str) -> PlatformAPIAdapter:
        """Create an adapter for the given platform."""
        platform_lower = platform.lower()
        if platform_lower not in cls._adapters:
            raise ValueError(f"Unknown platform: {platform}")
        adapter_class = cls._adapters[platform_lower]
        return adapter_class()
