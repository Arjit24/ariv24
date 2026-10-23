import pytest


@pytest.mark.django_db
@pytest.mark.parametrize("host", ["localhost", "xrefcodes.localhost"])
def test_healthz_on_both_hosts(client, host):
    response = client.get("/healthz", HTTP_HOST=host)
    assert response.status_code == 200
    assert response.content == b"ok"
