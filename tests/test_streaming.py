from streaming.jobs.streaming_analytics import funnel_metrics


def test_funnel_metrics():
    events = [{"customer_id":"C1", "event_type":"page_view", "event_timestamp":"2026-01-01T00:00:00+00:00"}, {"customer_id":"C1", "event_type":"purchase", "event_timestamp":"2026-01-01T00:01:00+00:00"}]
    result = funnel_metrics(events)
    assert result["active_users"] == 1 and result["purchases"] == 1
