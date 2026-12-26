from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.db import Base, get_db
from app.main import app


def test_issue_lifecycle_and_validation(tmp_path):
    db_file = tmp_path / "test_devinsight.db"
    engine = create_engine(
        f"sqlite:///{db_file}", connect_args={"check_same_thread": False}
    )

    @event.listens_for(engine, "connect")
    def _fk_on(dbapi_connection, _):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    try:
        # 1. Health check
        r = client.get("/health")
        assert r.status_code == 200

        # 2. Missing ID -> 404
        assert client.get("/issues/9999").status_code == 404

        # 3. Invalid payload -> 422
        bad = client.post("/issues", json={"title": "x", "reporter_id": 1})
        assert bad.status_code == 422

        # 4. Normal workflow: user -> category -> issue -> invalid transition -> valid resolve
        user = client.post(
            "/users",
            json={"name": "Tester", "email": "tester@example.com", "role": "reporter"},
        )
        assert user.status_code == 201
        user_id = user.json()["id"]

        cat = client.post("/categories", json={"name": "API"})
        assert cat.status_code == 201
        cat_id = cat.json()["id"]

        created = client.post(
            "/issues",
            json={
                "title": "Login fails on timeout",
                "priority": "High",
                "reporter_id": user_id,
                "category_id": cat_id,
            },
        )
        assert created.status_code == 201
        issue_id = created.json()["id"]

        # Invalid jump Open -> Closed
        bad_transition = client.patch(f"/issues/{issue_id}", json={"status": "Closed"})
        assert bad_transition.status_code == 400

        # Valid transition to Resolved with note
        resolved = client.patch(
            f"/issues/{issue_id}",
            json={"status": "Resolved", "resolution_note": "Fixed retry timeout"},
        )
        assert resolved.status_code == 200
        assert resolved.json()["status"] == "Resolved"
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
