"""Tests for the Metrics Dashboard endpoint (GET /api/v1/metrics/summary).

Covers:
  - Edge cases: no posts, no approved posts, one approved post with zero revisions,
    soft-deleted rows excluded, multiple change requests, Tier 2 flag gating.
  - Authorization: non-member gets 404 (matching campaign_for_member); overview
    excludes campaigns the user is not part of.
"""
from types import SimpleNamespace

import pytest

from app.controllers import metrics as metrics_controller
from tests.helpers import PRESENT


@pytest.fixture(autouse=True)
def _clear_metrics_cache():
    """Ensure the in-process TTL cache does not leak across test assertions."""
    metrics_controller._cache._store.clear()
    yield
    metrics_controller._cache._store.clear()


def _create_world_with_metrics(api, users, generate_content=True):
    """Create alice's brand+campaign, optionally generate content for it."""
    for u in vars(users).values():
        api.get("/me", u)

    brand = api.post("/brands", users.alice, json={
        "name": "MetricsCo", "tone": "direct",
        "preferred_terms": [], "avoided_terms": [],
    }).json()
    campaign = api.post("/campaigns", users.alice, json={
        "brand_id": brand["id"], "name": "Metrics Campaign", "description": "For metrics tests",
    }).json()
    api.post(f"/campaigns/{campaign['id']}/members", users.alice,
             json={"email": users.bob.email, "member_role": "creator"})
    api.post(f"/campaigns/{campaign['id']}/members", users.alice,
             json={"email": users.carol.email, "member_role": "reviewer"})

    result = SimpleNamespace(brand_id=brand["id"], campaign_id=campaign["id"])

    if generate_content:
        brief_r = api.post(f"/campaigns/{campaign['id']}/briefs", users.bob, json={
            "topic": "Metrics test brief", "objective": "Test metrics",
            "platforms": ["linkedin", "instagram"],
        })
        assert brief_r.status_code == 201, brief_r.text
        gen_r = api.post(f"/briefs/{brief_r.json()['id']}/generate", users.bob)
        assert gen_r.status_code == 201, gen_r.text
        result.pieces = {p["platform"]: p["id"] for p in gen_r.json()["pieces"]}

    return result


# ---------------------------------------------------------------------------
# No posts case
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-1")
def test_metrics_no_posts(api, users):
    """When a campaign has no content, all KPI counts are 0 and rates are null."""
    world = _create_world_with_metrics(api, users, generate_content=False)
    r = api.get("/metrics/summary", users.alice,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    api.check(r, 200,
              kpis__posts_generated=0,
              kpis__posts_approved=0,
              kpis__approved_without_changes_rate=None,
              kpis__avg_revision_requests_per_approved_post=None,
              kpis__median_hours_to_approval=None)


# ---------------------------------------------------------------------------
# No approved posts case
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-2")
def test_metrics_no_approved_posts(api, users):
    """When all posts are pending, posts_approved=0 and approval-dependent KPIs are null."""
    world = _create_world_with_metrics(api, users, generate_content=True)
    r = api.get("/metrics/summary", users.alice,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    api.check(r, 200,
              kpis__posts_generated=2,
              kpis__posts_approved=0,
              kpis__approved_without_changes_rate=None,
              kpis__median_hours_to_approval=None)


# ---------------------------------------------------------------------------
# One approved post, zero revisions
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-3")
def test_metrics_one_approved_no_revisions(api, users):
    """An approved post with no changes_requested => rate=1.0, avg_revisions=0.0."""
    world = _create_world_with_metrics(api, users, generate_content=True)
    piece_id = world.pieces["linkedin"]

    r_app = api.post(f"/content/{piece_id}/approve", users.carol)
    assert r_app.status_code == 200, r_app.text

    r = api.get("/metrics/summary", users.alice,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    assert r.status_code == 200, r.text
    kpis = r.json()["kpis"]
    assert kpis["posts_approved"] == 1
    assert kpis["approved_without_changes_rate"] == 1.0
    assert kpis["avg_revision_requests_per_approved_post"] == 0.0
    assert kpis["median_hours_to_approval"] is not None
    assert kpis["avg_hours_to_approval"] is not None


# ---------------------------------------------------------------------------
# Multiple change requests then approval
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-4")
def test_metrics_multiple_change_requests(api, users):
    """avg_revision_requests reflects the total changes_requested count."""
    world = _create_world_with_metrics(api, users, generate_content=True)
    piece_id = world.pieces["instagram"]

    r1 = api.post(f"/content/{piece_id}/request-changes", users.carol,
                  json={"feedback": "Please revise the opening."})
    assert r1.status_code == 200, r1.text

    r2 = api.post(f"/content/{piece_id}/request-changes", users.carol,
                  json={"feedback": "Still needs a stronger CTA."})
    assert r2.status_code == 200, r2.text

    r_app = api.post(f"/content/{piece_id}/approve", users.carol)
    assert r_app.status_code == 200, r_app.text

    r = api.get("/metrics/summary", users.alice,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    assert r.status_code == 200, r.text
    kpis = r.json()["kpis"]
    assert kpis["posts_approved"] == 1
    assert kpis["approved_without_changes_rate"] == 0.0
    assert kpis["avg_revision_requests_per_approved_post"] == 2.0


# ---------------------------------------------------------------------------
# Soft-deleted pieces are excluded
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-5")
def test_metrics_excludes_soft_deleted(api, users):
    """Soft-deleted content pieces must not appear in the metrics count."""
    world = _create_world_with_metrics(api, users, generate_content=True)

    r_before = api.get("/metrics/summary", users.alice,
                       params={"scope": "campaign", "campaign_id": world.campaign_id})
    assert r_before.status_code == 200, r_before.text
    generated_before = r_before.json()["kpis"]["posts_generated"]
    assert generated_before == 2

    piece_id = world.pieces["linkedin"]
    del_r = api.delete(f"/content/{piece_id}", users.alice, params={"confirm": "true"})
    assert del_r.status_code == 204, del_r.text

    metrics_controller._cache._store.clear()
    r_after = api.get("/metrics/summary", users.alice,
                      params={"scope": "campaign", "campaign_id": world.campaign_id})
    api.check(r_after, 200, kpis__posts_generated=generated_before - 1)


# ---------------------------------------------------------------------------
# Authorization: non-member gets 404 (per campaign_for_member)
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-6")
def test_metrics_campaign_non_member_forbidden(api, users):
    """A user who is not a member of the campaign is denied on scope=campaign."""
    world = _create_world_with_metrics(api, users, generate_content=False)
    r = api.get("/metrics/summary", users.eve,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    assert r.status_code in (403, 404)


# ---------------------------------------------------------------------------
# Authorization: overview excludes other users' campaigns
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-7")
def test_metrics_overview_scoped_to_user(api, users):
    """Overview must only include campaigns the requesting user is part of."""
    _create_world_with_metrics(api, users, generate_content=False)

    api.get("/me", users.eve)
    eve_brand = api.post("/brands", users.eve, json={
        "name": "Eve's Brand", "tone": "bold", "preferred_terms": [], "avoided_terms": [],
    }).json()
    eve_campaign = api.post("/campaigns", users.eve, json={
        "brand_id": eve_brand["id"], "name": "Eve Campaign",
    }).json()
    eve_brief = api.post(f"/campaigns/{eve_campaign['id']}/briefs", users.eve, json={
        "topic": "Eve brief", "objective": "Private", "platforms": ["blog"],
    }).json()
    api.post(f"/briefs/{eve_brief['id']}/generate", users.eve)

    r = api.get("/metrics/summary", users.alice, params={"scope": "overview"})
    api.check(r, 200, kpis__posts_generated=0)


# ---------------------------------------------------------------------------
# Funnel shape
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-8")
def test_metrics_funnel_shape(api, users):
    """Funnel must have 3 stages: generated, reviewed, approved."""
    world = _create_world_with_metrics(api, users, generate_content=True)
    api.post(f"/content/{world.pieces['linkedin']}/approve", users.carol)

    r = api.get("/metrics/summary", users.alice,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    assert r.status_code == 200, r.text
    assert r.json()["funnel"] == [
        {"stage": "generated", "count": 2},
        {"stage": "reviewed", "count": 1},
        {"stage": "approved", "count": 1},
    ]


# ---------------------------------------------------------------------------
# Tier 2 disabled by default
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-9")
def test_metrics_tier2_disabled_by_default(api, users):
    """Tier 2 block must have available=false when METRICS_TIER2_ENABLED is not set."""
    world = _create_world_with_metrics(api, users, generate_content=False)
    r = api.get("/metrics/summary", users.alice,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    api.check(r, 200, tier2__available=False)


# ---------------------------------------------------------------------------
# Default date range applied & response shape
# ---------------------------------------------------------------------------

@pytest.mark.us("US-METRICS-10")
def test_metrics_default_date_range(api, users):
    """When no from/to is provided the endpoint still returns a valid response."""
    world = _create_world_with_metrics(api, users, generate_content=True)
    r = api.get("/metrics/summary", users.alice,
                params={"scope": "campaign", "campaign_id": world.campaign_id})
    api.check(r, 200, kpis=PRESENT, funnel=PRESENT, by_platform=PRESENT,
              revisions_over_time=PRESENT, tier2=PRESENT)
