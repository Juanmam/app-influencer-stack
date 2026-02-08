# Influencer Business Intelligence MVP

A cross-platform influencer business intelligence application that helps creators understand:
- **Cross-platform growth** - Track follower growth across all platforms
- **Revenue flows** - Unified revenue tracking and aggregation
- **Attribution** - Understand how one platform contributes to another

## Architecture

This MVP follows **clean architecture** principles with clear separation of concerns:

```
app-influencer-stack/
├── domain/              # Core business entities and abstractions
│   ├── entities.py      # Creator, Channel, ContentAsset, MetricEvent, RevenueEvent
│   └── channel_strategy.py  # Strategy pattern for platform-specific behavior
├── application/         # Business logic services
│   └── services.py      # GrowthAnalysisService, RevenueAggregationService, AttributionService
├── infrastructure/      # External integrations and data persistence
│   ├── platform_adapters.py  # Platform API adapters (mocked for MVP)
│   └── repository.py    # In-memory data repository
├── api/                 # REST API layer
│   ├── controllers.py   # Request handlers
│   └── routes.py        # FastAPI route definitions
├── main.py              # Application entry point
├── seed_data.py         # Sample data generator
└── requirements.txt     # Python dependencies
```

### Design Patterns

- **Strategy Pattern**: `ChannelStrategy` for platform-specific behavior (TikTok, Instagram, Twitch, OnlyFans)
- **Adapter Pattern**: `PlatformAPIAdapter` for abstracting external platform APIs
- **Repository Pattern**: `InMemoryRepository` for data persistence abstraction

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Seed Sample Data

```bash
python seed_data.py
```

This will create a sample creator with channels, content, and metrics. **Note the creator_id** that's printed - you'll need it for API calls.

### 3. Start the API Server

```bash
python main.py
```

The API will be available at `http://localhost:8000`

### 4. Explore the API

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

## API Endpoints

### Root
- `GET /` - API information and available endpoints

### Channels
- `GET /channels/{creator_id}` - Get all channels for a creator
- `POST /channels/{creator_id}` - Create a new channel
  ```json
  {
    "platform": "tiktok",
    "handle": "@username"
  }
  ```

### Metrics
- `GET /metrics/{creator_id}` - Get growth metrics, spikes, and cross-channel correlations

### Revenue
- `GET /revenue/{creator_id}` - Get revenue aggregated by channel, content type, and over time

### Dashboard
- `GET /dashboard/summary/{creator_id}` - Comprehensive dashboard summary
  - Followers by channel
  - Revenue by channel
  - Funnel data (discovery → monetization flows)

## Core Concepts

### Channel Strategy Pattern

Each platform has a specific strategy that defines:
- How to fetch metrics
- How to fetch revenue
- The channel's role in the creator's ecosystem

```python
# Example: TikTok is a discovery platform
tiktok_strategy = ChannelFactory.create_strategy("tiktok", channel_id, adapter)
role = tiktok_strategy.channel_role()  # ChannelRole.DISCOVERY
```

### Channel Roles

- **DISCOVERY**: Platform for finding new audiences (e.g., TikTok)
- **ENGAGEMENT**: Platform for building community (e.g., Instagram)
- **MONETIZATION**: Platform for direct revenue (e.g., Twitch, OnlyFans)
- **CROSS_POLLINATION**: Platform that drives traffic to others

### Event-Based Data Model

The system uses events rather than snapshots:
- `MetricEvent`: Tracks follower deltas, views, clicks, etc. over time
- `RevenueEvent`: Tracks money movement with timestamps

This enables:
- Time-series analysis
- Attribution correlation
- Historical trend analysis

## Attribution (v0)

The MVP includes a simple attribution system:

1. **Time-window correlation**: Revenue events within N hours of content metrics
2. **Cross-platform growth**: Growth in one channel correlated with activity in another
3. **Directional insights**: Shows relationships, not exact causation

Attribution confidence levels:
- **Low**: Directional only (v0 heuristic)
- **Medium**: Time-window correlation
- **High**: (Future: ML-based attribution)

## Example Usage

```python
# Using the API
import requests

creator_id = "your-creator-id-here"

# Get dashboard summary
response = requests.get(f"http://localhost:8000/dashboard/summary/{creator_id}")
dashboard = response.json()

print(f"Total followers: {dashboard['summary']['total_followers']}")
print(f"Total revenue: ${dashboard['summary']['total_revenue']:.2f}")
```

## Success Criteria

✅ **A creator can see all platforms in one place**
- Unified dashboard showing all channels

✅ **Revenue and growth are unified**
- Single API endpoint for comprehensive view

✅ **It is clear which platforms help others grow**
- Attribution service shows cross-platform correlations
- Funnel data shows discovery → monetization flows

✅ **The architecture is clean and extensible**
- Clear separation of concerns
- Easy to add new platforms (implement `ChannelStrategy` + `PlatformAPIAdapter`)
- Business logic in services, not controllers

## 🔮 Future Enhancements

- Real platform API integrations (replace mocked adapters)
- SQLite/PostgreSQL persistence (replace in-memory repository)
- ML-based attribution models
- Real-time metric ingestion
- Multi-tenant support
- Authentication and authorization

## Notes

- **No authentication**: MVP assumes single-tenant usage
- **Mocked data**: Platform adapters return simulated data
- **In-memory storage**: Data is lost on server restart (use seed script to repopulate)
- **Type hints**: Code uses Python type hints for better IDE support

## Development

The codebase is structured for easy extension:

1. **Add a new platform**: 
   - Create `NewPlatformStrategy` in `domain/channel_strategy.py`
   - Create `NewPlatformAPIAdapter` in `infrastructure/platform_adapters.py`
   - Register in factories

2. **Add a new service**:
   - Create service class in `application/services.py`
   - Add controller in `api/controllers.py`
   - Add routes in `api/routes.py`

3. **Change persistence**:
   - Replace `InMemoryRepository` with SQLite/PostgreSQL implementation
   - Keep the same interface