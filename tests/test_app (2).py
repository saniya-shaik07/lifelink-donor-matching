import pytest

from app import create_app
from matcher import compatible


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "test.db", admin_password="secret")
    return app.test_client()


def post(client, url, **data):
    client.get("/")
    with client.session_transaction() as s:
        data["csrf"] = s["csrf"]
    return client.post(url, data=data, follow_redirects=True)


PERSON = {"name": "Asha", "age": "30", "blood": "A", "organ": "Kidney", "city": "Pune"}


def login(client):
    return post(client, "/login", password="secret")


def test_blood_rule():
    donor = {"organ": "Kidney", "blood": "A"}
    assert compatible(donor, {"organ": "Kidney", "blood": "AB"})
    assert not compatible(donor, {"organ": "Kidney", "blood": "O"})
    assert not compatible(donor, {"organ": "Liver", "blood": "A"})


def test_dashboard_needs_login(client):
    assert client.get("/dashboard").status_code == 302
    assert client.get("/match/1").status_code == 302


def test_wrong_password(client):
    assert b"Wrong password" in post(client, "/login", password="nope").data


def test_post_without_csrf_is_rejected(client):
    assert client.post("/register/donor", data=PERSON).status_code == 400


@pytest.mark.parametrize("change", [{"age": "17"}, {"age": "abc"},
                                    {"name": " "}, {"blood": "Z"}])
def test_bad_donor_is_not_saved(client, change):
    post(client, "/register/donor", **{**PERSON, **change, "consent": "yes"})
    login(client)
    assert b"0 donors" in client.get("/dashboard").data


def test_register_match_and_delete(client):
    post(client, "/register/donor", **PERSON, consent="yes")
    post(client, "/register/recipient", **{**PERSON, "name": "Ravi"},
         urgency="5", waiting="400")
    login(client)
    assert b"Ravi" in client.get("/match/1").data
    post(client, "/delete/recipient/1")
    assert b"No compatible recipients" in client.get("/match/1").data


def test_unknown_donor(client):
    login(client)
    assert client.get("/match/999").status_code == 404
