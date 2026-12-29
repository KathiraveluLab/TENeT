"""Checks which places the Alaska bounds in /api/cat/performance keep."""

import pytest

from database.models import OoklaPerformance


def _shown(db_session, lat, lon):
    db_session.add(
        OoklaPerformance(
            quadkey="tile",
            centroid_lat=lat,
            centroid_lon=lon,
            avg_d_kbps=30000,
            tests=5,
            devices=2,
            year=2025,
            quarter=1,
        )
    )
    db_session.commit()

    from app import app

    response = app.test_client().get("/api/cat/performance")
    return response.get_json()["count"] == 1


@pytest.mark.parametrize(
    "lat, lon",
    [
        pytest.param(63.7797, -171.7381, id="Gambell"),
        pytest.param(63.6867, -170.4722, id="Savoonga"),
        pytest.param(57.1211, -170.2778, id="St. Paul"),
        pytest.param(56.5936, -169.5494, id="St. George"),
        pytest.param(65.7583, -168.9528, id="Diomede"),
        pytest.param(65.6094, -168.0875, id="Wales"),
    ],
)
def test_western_alaska_villages_are_shown(db_session, lat, lon):
    assert _shown(db_session, lat, lon)


@pytest.mark.parametrize(
    "lat, lon",
    [
        pytest.param(66.16, -169.81, id="Uelen"),
        pytest.param(64.42, -173.23, id="Provideniya"),
    ],
)
def test_nearby_russian_villages_are_not_shown(db_session, lat, lon):
    assert not _shown(db_session, lat, lon)
