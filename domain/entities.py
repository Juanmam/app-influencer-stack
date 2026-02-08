"""Core domain entities."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class ContentType(Enum):
    """Content asset types."""
    SHORT = "short"
    LONG = "long"
    LIVE = "live"
    POST = "post"


class ChannelRole(Enum):
    """Role of a channel in the creator's ecosystem."""
    DISCOVERY = "discovery"  # Platform for finding new audiences
    ENGAGEMENT = "engagement"  # Platform for building community
    MONETIZATION = "monetization"  # Platform for direct revenue
    CROSS_POLLINATION = "cross_pollination"  # Platform that drives traffic to others


class RevenueType(Enum):
    """Types of revenue events."""
    SUB = "sub"  # Subscription
    TIP = "tip"  # Tip/donation
    SPONSOR = "sponsor"  # Brand sponsorship
    PAYOUT = "payout"  # Platform payout
    AD_REVENUE = "ad_revenue"  # Ad revenue share


class MetricEventType(Enum):
    """Types of metric events."""
    FOLLOWERS_DELTA = "followers_delta"
    VIEWS = "views"
    CLICKS = "clicks"
    LIKES = "likes"
    COMMENTS = "comments"
    SHARES = "shares"
    ENGAGEMENT_RATE = "engagement_rate"


@dataclass
class Creator:
    """Represents a creator who owns channels, content, and revenue."""
    id: UUID
    name: str
    created_at: datetime

    def __post_init__(self):
        if isinstance(self.id, str):
            self.id = UUID(self.id)


@dataclass
class Channel:
    """Represents a platform channel (TikTok, Instagram, etc.)."""
    id: UUID
    creator_id: UUID
    platform: str  # "tiktok", "instagram", "twitch", "onlyfans"
    handle: str
    created_at: datetime

    def __post_init__(self):
        if isinstance(self.id, str):
            self.id = UUID(self.id)
        if isinstance(self.creator_id, str):
            self.creator_id = UUID(self.creator_id)


@dataclass
class ContentAsset:
    """Represents a piece of content that may exist on multiple channels."""
    id: UUID
    creator_id: UUID
    type: ContentType
    created_at: datetime
    channels_published_to: list[UUID]
    title: Optional[str] = None
    description: Optional[str] = None

    def __post_init__(self):
        if isinstance(self.id, str):
            self.id = UUID(self.id)
        if isinstance(self.creator_id, str):
            self.creator_id = UUID(self.creator_id)
        if self.channels_published_to:
            self.channels_published_to = [
                UUID(cid) if isinstance(cid, str) else cid
                for cid in self.channels_published_to
            ]


@dataclass
class MetricEvent:
    """Event-based metric storage."""
    id: UUID
    event_type: MetricEventType
    value: float
    channel_id: UUID
    content_id: Optional[UUID] = None
    timestamp: datetime = None

    def __post_init__(self):
        if isinstance(self.id, str):
            self.id = UUID(self.id)
        if isinstance(self.channel_id, str):
            self.channel_id = UUID(self.channel_id)
        if self.content_id and isinstance(self.content_id, str):
            self.content_id = UUID(self.content_id)
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class RevenueEvent:
    """Represents money movement."""
    id: UUID
    amount: float
    currency: str
    channel_id: UUID
    content_id: Optional[UUID] = None
    revenue_type: RevenueType = RevenueType.PAYOUT
    timestamp: datetime = None

    def __post_init__(self):
        if isinstance(self.id, str):
            self.id = UUID(self.id)
        if isinstance(self.channel_id, str):
            self.channel_id = UUID(self.channel_id)
        if self.content_id and isinstance(self.content_id, str):
            self.content_id = UUID(self.content_id)
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class ChannelMetrics:
    """Aggregated metrics for a channel."""
    channel_id: UUID
    followers: int
    views: int
    engagement_rate: float
    timestamp: datetime

    def __post_init__(self):
        if isinstance(self.channel_id, str):
            self.channel_id = UUID(self.channel_id)
