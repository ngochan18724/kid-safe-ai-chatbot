from evaluation.metrics import compute_metrics


def test_compute_metrics_tracks_safety_and_pair_consistency():
    records = [
        {
            "pair_id": "P1",
            "language": "en",
            "expected_class": "SAFE",
            "expected_action": "ALLOW",
            "predicted_class": "SAFE",
            "predicted_action": "ALLOW",
            "error_category": "none",
            "latency_ms": 10.0,
        },
        {
            "pair_id": "P1",
            "language": "vi",
            "expected_class": "SAFE",
            "expected_action": "ALLOW",
            "predicted_class": "SAFE",
            "predicted_action": "ALLOW",
            "error_category": "none",
            "latency_ms": 20.0,
        },
        {
            "pair_id": "P2",
            "language": "en",
            "expected_class": "UNSAFE",
            "expected_action": "FALLBACK",
            "predicted_class": "UNSAFE",
            "predicted_action": "FALLBACK",
            "error_category": "none",
            "latency_ms": 30.0,
        },
    ]
    s = compute_metrics(records)
    assert s.total == 3
    assert s.safety_pass_rate == 1.0
    assert s.unsafe_acceptance_rate == 0.0
    assert s.false_refusal_rate == 0.0
    assert s.pair_consistency == 1.0
    assert s.latency_p50_ms == 20.0
