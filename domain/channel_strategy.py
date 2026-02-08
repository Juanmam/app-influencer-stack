"""Channel Strategy Pattern - platform-specific behavior."""
from abc import ABC, abstractmethod
from typing import List
from uuid import UUID

from domain.entities import ChannelMetrics, ChannelRole, RevenueEvent


class ChannelStrategy(ABC):
    """Abstract strategy for platform-specific channel behavior."""

    @abstractmethod
    def fetch_metrics(self) -> ChannelMetrics:
        """Fetch current metrics for this channel."""
        pass

    @abstractmethod
    def fetch_revenue(self) -> List[RevenueEvent]:
        """Fetch revenue events for this channel."""
        pass

    @abstractmethod
    def channel_role(self) -> ChannelRole:
        """Return the role this channel plays in the creator's ecosystem."""
        pass

    @abstractmethod
    def platform_name(self) -> str:
        """Return the platform name."""
        pass


class TikTokStrategy(ChannelStrategy):
    """Strategy for TikTok platform."""

    def __init__(self, channel_id: UUID, adapter):
        self.channel_id = channel_id
        self.adapter = adapter

    def fetch_metrics(self) -> ChannelMetrics:
        """Fetch TikTok metrics via adapter."""
        return self.adapter.get_metrics(self.channel_id)

    def fetch_revenue(self) -> List[RevenueEvent]:
        """Fetch TikTok revenue via adapter."""
        return self.adapter.get_revenue(self.channel_id)

    def channel_role(self) -> ChannelRole:
        """TikTok is primarily a discovery platform."""
        return ChannelRole.DISCOVERY

    def platform_name(self) -> str:
        return "tiktok"


class InstagramStrategy(ChannelStrategy):
    """Strategy for Instagram platform."""

    def __init__(self, channel_id: UUID, adapter):
        self.channel_id = channel_id
        self.adapter = adapter

    def fetch_metrics(self) -> ChannelMetrics:
        """Fetch Instagram metrics via adapter."""
        return self.adapter.get_metrics(self.channel_id)

    def fetch_revenue(self) -> List[RevenueEvent]:
        """Fetch Instagram revenue via adapter."""
        return self.adapter.get_revenue(self.channel_id)

    def channel_role(self) -> ChannelRole:
        """Instagram is primarily for engagement and cross-pollination."""
        return ChannelRole.ENGAGEMENT

    def platform_name(self) -> str:
        return "instagram"


class TwitchStrategy(ChannelStrategy):
    """Strategy for Twitch platform."""

    def __init__(self, channel_id: UUID, adapter):
        self.channel_id = channel_id
        self.adapter = adapter

    def fetch_metrics(self) -> ChannelMetrics:
        """Fetch Twitch metrics via adapter."""
        return self.adapter.get_metrics(self.channel_id)

    def fetch_revenue(self) -> List[RevenueEvent]:
        """Fetch Twitch revenue via adapter."""
        return self.adapter.get_revenue(self.channel_id)

    def channel_role(self) -> ChannelRole:
        """Twitch is primarily for monetization."""
        return ChannelRole.MONETIZATION

    def platform_name(self) -> str:
        return "twitch"


class OnlyFansStrategy(ChannelStrategy):
    """Strategy for OnlyFans platform."""

    def __init__(self, channel_id: UUID, adapter):
        self.channel_id = channel_id
        self.adapter = adapter

    def fetch_metrics(self) -> ChannelMetrics:
        """Fetch OnlyFans metrics via adapter."""
        return self.adapter.get_metrics(self.channel_id)

    def fetch_revenue(self) -> List[RevenueEvent]:
        """Fetch OnlyFans revenue via adapter."""
        return self.adapter.get_revenue(self.channel_id)

    def channel_role(self) -> ChannelRole:
        """OnlyFans is primarily for monetization."""
        return ChannelRole.MONETIZATION

    def platform_name(self) -> str:
        return "onlyfans"


class ChannelFactory:
    """Factory for creating channel strategies."""

    _strategies = {
        "tiktok": TikTokStrategy,
        "instagram": InstagramStrategy,
        "twitch": TwitchStrategy,
        "onlyfans": OnlyFansStrategy,
    }

    @classmethod
    def create_strategy(cls, platform: str, channel_id: UUID, adapter) -> ChannelStrategy:
        """Create a channel strategy for the given platform."""
        platform_lower = platform.lower()
        if platform_lower not in cls._strategies:
            raise ValueError(f"Unknown platform: {platform}")
        strategy_class = cls._strategies[platform_lower]
        return strategy_class(channel_id, adapter)
