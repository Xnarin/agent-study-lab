import os
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.fixture
def server(db_path):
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
            env=dict(os.environ, ASL_PORT=str(port), ASL_DEV="1", ASL_PROVIDER="mock"),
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
