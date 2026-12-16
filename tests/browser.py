import os
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.fixture
def server(db_path, request):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    processes = []

    def restart():
        if processes:
            processes[-1].terminate()
            processes[-1].wait()
        p = subprocess.Popen(
            [sys.executable, "-m", "backend.app.main"],
            env=dict(
                os.environ,
                ASL_PORT=str(port),
                ASL_DEV="1",
                ASL_PROVIDER=getattr(request, "param", "mock"),
            ),
        )
        processes.append(p)
        for _ in range(100):
            if p.poll() is not None:
                raise RuntimeError("launcher failed")
            try:
                with urlopen(url + "/api/health", timeout=0.25):
                    return
            except OSError:
                time.sleep(0.1)
        raise TimeoutError(url)

    try:
        restart()
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.goto(url)
            yield page, restart
            browser.close()
    finally:
        for p in processes:
            p.terminate()
            p.wait()


@pytest.mark.at("AT-59")
def test_launch(server):
    expect(server[0].get_by_role("heading", name="Agent Study Lab")).to_be_visible()


@pytest.mark.at("AT-16")
def test_review(server):
    page, _ = server
    origin = page.url.rstrip("/")
    from backend.app.db.cards import create_card
    from backend.app.db.store import transaction

    with transaction(True) as d:
        for q in d.rows(
            "select * from questions where concept_id='cs.process_thread' and review_default=1"
        ):
            create_card(d, q)
    page.goto(origin + "/?run=review#review")
    expect(page.get_by_role("heading", name="기대 답변")).to_have_count(0)
    page.get_by_role("textbox", name="복습 답변").fill("나의 답")
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", name="기대 답변")).to_be_visible()
    page.keyboard.press("3")
    page.get_by_role("button", name="건너뛰기").click()
    expect(page.get_by_role("heading", name="기대 답변")).to_be_visible()
    with transaction() as d:
        assert (
            d.one("select * from attempts order by created_at desc")["assistance"]
            == "answer_seen"
        )


def role(p, kind, name):
    return p.get_by_role(kind, name=name, exact=True)


def click(p, name):
    role(p, "button", name).click()


def link(p, name):
    role(p, "link", name).first.click()


@pytest.mark.at("AT-01", "AT-74", "AT-23")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_today(server):
    p, _ = server
    from backend.app.db.cards import create_card
    from backend.app.db.store import transaction

    with transaction(True) as d:
        for q in d.rows("select * from questions where card_eligible=1 limit 19"):
            create_card(d, q)
    p.reload()
    for budget, n in [(25, 5), (50, 10), (90, 18)]:
        click(p, str(budget) + "분")
        expect(p.get_by_text(f"복습 예정 {n}개 · 약 {n * 2}분")).to_be_visible()
    expect(role(p, "button", "학습 시작")).to_have_count(1)
    expect(p.get_by_text("처음 시작 순서", exact=False)).to_be_visible()
    p.reload()
    expect(role(p, "button", "학습 시작")).to_be_focused()
    p.keyboard.press("Enter")
    click(p, "일시 중지")
    expect(role(p, "button", "이어서")).to_be_visible()
    link(p, "오늘")
    expect(p.get_by_text("이어서 공부", exact=False)).to_be_visible()
    link(p, "다른 주제 고르기")
    role(p, "searchbox", "개념 검색").fill("async_concurrency")
    expect(p.get_by_text("먼저 살펴보면", exact=False)).to_be_visible()
    click(p, "동시성·병렬성과 비동기 I/O 학습 시작")
    click(p, "학습 종료")
    link(p, "요약 보기")
    expect(role(p, "textbox", "학습 입력")).to_have_count(0)
    original = p.url.split("/")[-1]
    click(p, "이어서 새 세션")
    expect(role(p, "button", "학습 종료")).to_be_visible()
    with transaction() as d:
        assert d.get("study_sessions", original)["status"] == "completed"
        assert (
            d.one("select * from study_sessions where status='active'")[
                "parent_session_id"
            ]
            == original
        )
