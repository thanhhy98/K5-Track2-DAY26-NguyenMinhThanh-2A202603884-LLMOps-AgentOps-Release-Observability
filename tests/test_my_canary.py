from lab.canary import StickyRouter


def test_ramp_preserves_existing_assignment_and_only_routes_new_sessions():
    router = StickyRouter()
    transitioning = next(f"ticket-{i}" for i in range(1000) if 5 <= router.bucket(f"ticket-{i}") < 25)
    router.set_percent(5)
    assert router.assign(transitioning) == "stable"

    router.set_percent(25)
    assert router.assign(transitioning) == "stable"
    router.end_session(transitioning)
    assert router.assign(transitioning) == "canary"


def test_abort_drains_open_canary_sessions_and_routes_new_sessions_to_stable():
    router = StickyRouter()
    router.set_percent(100)
    assert router.assign("ticket-z") == "canary"
    assert router.assign("ticket-a") == "canary"
    assert router.assign("closed-ticket") == "canary"
    router.end_session("closed-ticket")

    assert router.abort() == ["ticket-a", "ticket-z"]
    assert router.aborted
    assert router.canary_percent == 0
    assert router.assign("ticket-a") == "canary"
    router.set_percent(100)
    assert router.assign("new-ticket") == "stable"
