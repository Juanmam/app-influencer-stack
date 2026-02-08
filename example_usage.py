"""Example usage of the Influencer Business Intelligence API."""
import requests
import json
import sys

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8000"


def example_usage():
    """Demonstrate API usage."""
    print("Influencer Business Intelligence API - Example Usage\n")

    # 1. Seed sample data
    print("1. Seeding sample data...")
    response = requests.post(f"{BASE_URL}/seed")
    if response.status_code == 200:
        data = response.json()
        creator_id = data["creator_id"]
        print(f"   [OK] Created creator: {creator_id}\n")
    else:
        print(f"   [ERROR] Error: {response.text}\n")
        return

    # 2. Get channels
    print("2. Fetching channels...")
    response = requests.get(f"{BASE_URL}/channels/{creator_id}")
    channels = response.json()["channels"]
    print(f"   [OK] Found {len(channels)} channels:")
    for ch in channels:
        print(f"      - {ch['platform']}: {ch['handle']}")
    print()

    # 3. Get metrics
    print("3. Fetching growth metrics...")
    response = requests.get(f"{BASE_URL}/metrics/{creator_id}")
    metrics = response.json()
    print(f"   [OK] Growth data for {len(metrics['growth_by_channel'])} channels")
    print(f"   [OK] Found {len(metrics['cross_channel_correlations'])} cross-channel correlations")
    print()

    # 4. Get revenue
    print("4. Fetching revenue data...")
    response = requests.get(f"{BASE_URL}/revenue/{creator_id}")
    revenue = response.json()
    total_revenue = sum(
        ch["total_revenue"] for ch in revenue["revenue_by_channel"].values()
    )
    print(f"   [OK] Total revenue: ${total_revenue:.2f}")
    print(f"   [OK] Revenue across {len(revenue['revenue_by_channel'])} channels")
    print()

    # 5. Get dashboard summary
    print("5. Fetching dashboard summary...")
    response = requests.get(f"{BASE_URL}/dashboard/summary/{creator_id}")
    dashboard = response.json()
    summary = dashboard["summary"]
    print(f"   [OK] Total followers: {summary['total_followers']:,}")
    print(f"   [OK] Total revenue: ${summary['total_revenue']:.2f}")
    print(f"   [OK] Channel count: {summary['channel_count']}")
    print(f"   [OK] Discovery channels: {len(dashboard['funnel_data']['discovery_channels'])}")
    print(f"   [OK] Monetization channels: {len(dashboard['funnel_data']['monetization_channels'])}")
    print()

    print("Example complete! Visit http://localhost:8000/docs for interactive API docs.")


if __name__ == "__main__":
    try:
        example_usage()
    except requests.exceptions.ConnectionError:
        print("[ERROR] Could not connect to API.")
        print("   Make sure the server is running: python main.py")
    except Exception as e:
        print(f"[ERROR] Error: {e}")
