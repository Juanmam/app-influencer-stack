"""Seed script to populate sample data for testing."""
from datetime import datetime, timedelta
from uuid import uuid4

from domain.entities import (
    Channel,
    ContentAsset,
    ContentType,
    Creator,
    MetricEvent,
    MetricEventType,
)
from infrastructure.repository import InMemoryRepository

# Initialize repository (for standalone script usage)
_repository = None


def seed_data(repository=None):
    """Create sample creator, channels, content, and metrics.
    
    Args:
        repository: Optional repository instance. If None, creates a new one.
    
    Returns:
        UUID of the created creator
    """
    if repository is None:
        repository = InMemoryRepository()
    # Create a creator
    creator = Creator(
        id=uuid4(),
        name="Sample Creator",
        created_at=datetime.now() - timedelta(days=365),
    )
    repository.create_creator(creator)

    # Create channels
    channels = []
    platforms = [
        ("tiktok", "@samplecreator"),
        ("instagram", "@samplecreator"),
        ("twitch", "samplecreator"),
        ("onlyfans", "samplecreator"),
    ]

    for platform, handle in platforms:
        channel = Channel(
            id=uuid4(),
            creator_id=creator.id,
            platform=platform,
            handle=handle,
            created_at=datetime.now() - timedelta(days=180),
        )
        repository.create_channel(channel)
        channels.append(channel)

    # Create some content assets
    content_types = [ContentType.SHORT, ContentType.LONG, ContentType.LIVE, ContentType.POST]
    for i, content_type in enumerate(content_types):
        # Publish to first 2-3 channels
        published_channels = [ch.id for ch in channels[:min(3, len(channels))]]
        
        content = ContentAsset(
            id=uuid4(),
            creator_id=creator.id,
            type=content_type,
            created_at=datetime.now() - timedelta(days=30 - i * 7),
            channels_published_to=published_channels,
            title=f"Sample {content_type.value} content {i+1}",
        )
        repository.create_content_asset(content)

        # Create some metric events for this content
        for j, channel_id in enumerate(published_channels):
            # Follower growth events
            for day in range(5):
                metric = MetricEvent(
                    id=uuid4(),
                    event_type=MetricEventType.FOLLOWERS_DELTA,
                    value=100 + (day * 50) + (j * 20),
                    channel_id=channel_id,
                    content_id=content.id,
                    timestamp=datetime.now() - timedelta(days=30 - day),
                )
                repository.create_metric_event(metric)

            # View events
            for day in range(3):
                metric = MetricEvent(
                    id=uuid4(),
                    event_type=MetricEventType.VIEWS,
                    value=1000 + (day * 200),
                    channel_id=channel_id,
                    content_id=content.id,
                    timestamp=datetime.now() - timedelta(days=20 - day),
                )
                repository.create_metric_event(metric)

    # Create some standalone channel metrics (not tied to content)
    for channel in channels:
        for day in range(10):
            metric = MetricEvent(
                id=uuid4(),
                event_type=MetricEventType.FOLLOWERS_DELTA,
                value=50 + (day * 10),
                channel_id=channel.id,
                timestamp=datetime.now() - timedelta(days=10 - day),
            )
            repository.create_metric_event(metric)

    print(f"✅ Seeded data for creator: {creator.id}")
    print(f"   - {len(channels)} channels")
    print(f"   - {len(repository.content_assets)} content assets")
    print(f"   - {len(repository.metric_events)} metric events")
    
    return creator.id


if __name__ == "__main__":
    _repository = InMemoryRepository()
    creator_id = seed_data(_repository)
    print(f"\n🎯 Use this creator_id for testing: {creator_id}")
