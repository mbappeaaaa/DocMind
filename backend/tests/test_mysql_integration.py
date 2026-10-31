"""MySQL 集成测试：验证生产库上的关键 API 链路。

运行前置：
    docker compose up -d mysql
    RUN_MYSQL_INTEGRATION=1 pytest tests/test_mysql_integration.py -m mysql -v
"""
from __future__ import annotations

import io

import pytest

pytestmark = pytest.mark.mysql


def test_mysql_healthz_reports_mysql(mysql_client):
    r = mysql_client.get("/healthz")
    assert r.status_code == 200
    body = r.json()
    assert body.get("status") == "ok"
    assert body.get("db") == "mysql"


def test_mysql_create_kb_then_list(mysql_auth_client):
    r = mysql_auth_client.post(
        "/api/v1/knowledge-bases",
        json={"name": "mysql-kb", "description": "mysql integration"},
    )
    assert r.status_code == 200
    kb_id = r.json()["data"]["id"]

    r2 = mysql_auth_client.get("/api/v1/knowledge-bases?page=1&page_size=20")
    assert r2.status_code == 200
    items = r2.json()["data"]["items"]
    assert any(x["id"] == kb_id for x in items)


def test_mysql_upload_creates_index_job(mysql_auth_client):
    r = mysql_auth_client.post(
        "/api/v1/knowledge-bases",
        json={"name": "mysql-kb-upload", "description": ""},
    )
    assert r.status_code == 200
    kb_id = r.json()["data"]["id"]

    pdf_bytes = io.BytesIO(b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF\n")
    files = {"file": ("mysql-test.pdf", pdf_bytes, "application/pdf")}
    r1 = mysql_auth_client.post(
        f"/api/v1/documents?kb_id={kb_id}&on_conflict=create",
        files=files,
    )
    assert r1.status_code == 202
    payload = r1.json()["data"]
    job_id = payload["job_id"]
    document_id = payload["document_id"]

    r_job = mysql_auth_client.get(f"/api/v1/index-jobs/{job_id}")
    assert r_job.status_code == 200
    data_job = r_job.json()["data"]
    assert data_job["id"] == job_id
    assert data_job["kb_id"] == kb_id

    r_latest = mysql_auth_client.get(
        f"/api/v1/index-jobs/documents/{document_id}/index-job"
    )
    assert r_latest.status_code == 200
    assert r_latest.json()["data"]["id"] == job_id


def test_mysql_user_row_persisted(mysql_auth_client, mysql_db_session):
    from sqlmodel import select

    from docmind.domain.models.user import User

    users = list(mysql_db_session.exec(select(User)).all())
    assert len(users) >= 1


def test_mysql_long_text_not_truncated(mysql_db_session):
    """MySQL 下 Text 列不被截断（回归：AutoString 在 MySQL 默认映射 VARCHAR(255)）。"""
    from sqlmodel import select

    from docmind.domain.models.document import Document

    doc = Document(kb_id="mysql-it-text", title="long-text-doc", content="长" * 2000)
    mysql_db_session.add(doc)
    mysql_db_session.commit()

    row = mysql_db_session.exec(
        select(Document).where(
            Document.kb_id == "mysql-it-text", Document.title == "long-text-doc"
        )
    ).first()
    assert row is not None
    assert len(row.content) == 2000
