import os
import re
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
            page = browser.new_page(reduced_motion="reduce")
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


@pytest.mark.at("AT-44", "AT-47", "AT-72", "AT-77")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_loop(server):
    p, _ = server
    expect(role(p, "button", "학습 시작")).to_be_visible()
    click(p, "학습 시작")
    text = role(p, "textbox", "학습 입력")
    expect(text).to_be_visible()
    click(p, "이해도 확인")
    toggle = role(p, "checkbox", "답변으로 제출")
    expect(toggle).to_be_checked()
    toggle.uncheck()
    payload = "<script>window.bad=1</script><img src=x onerror=alert(1)>"
    text.fill(payload)
    click(p, "보내기")
    expect(p.get_by_text(payload, exact=True)).to_be_visible()
    expect(p.locator("article img,article script")).to_have_count(0)
    expect(toggle).to_be_checked()
    text.fill("프로세스는 각자 주소 공간이 있고 스레드는 힙을 공유한다.")
    click(p, "보내기")
    expect(p.get_by_text("평가 대기", exact=True)).to_be_visible()
    p.get_by_text("자기평가", exact=True).click()
    for select in p.get_by_role("combobox").all()[1:]:
        select.select_option("correct")
    click(p, "자기평가 저장")
    expect(p.get_by_text("자기평가 · 충족", exact=True).first).to_be_visible()
    click(p, "학습 종료")
    expect(role(p, "link", "요약 보기")).to_be_visible()
    link(p, "학습 기록")
    p.get_by_role("main").get_by_role("link").first.click()
    expect(p.get_by_text("학습 요약", exact=True)).to_be_visible()
    expect(p.get_by_text("자기평가 · 충족", exact=True).first).to_be_visible()
    p.get_by_role("main").get_by_role("link", name="프로세스와 스레드").click()
    expect(role(p, "heading", "누적 노트")).to_be_visible()
    expect(p.get_by_text("자기평가 · 충족", exact=False).first).to_be_visible()
    link(p, "복습")
    role(p, "textbox", "복습 답변").fill("기억한 답")
    click(p, "답변 제출")
    expect(role(p, "heading", "기대 답변")).to_be_visible()
    click(p, "3 보통 · 생각한 뒤 기억함")
    expect(role(p, "textbox", "복습 답변")).to_be_visible()


@pytest.mark.at("AT-72")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_diagram(server):
    p, _ = server
    click(p, "학습 시작")
    text = role(p, "textbox", "학습 입력")
    text.fill(
        "```mermaid\n"
        "graph TD\n"
        "  P[프로세스] --> T1[스레드 하나]\n"
        '  P --> X["<img src=x onerror=window.bad=1>"]\n'
        '  click P "javascript:window.bad=1"\n'
        "```"
    )
    click(p, "보내기")
    chart = p.locator("article svg[role=img]")
    expect(chart).to_be_visible()
    expect(chart).to_contain_text("스레드 하나")
    expect(p.locator("article img,article script,article foreignObject")).to_have_count(
        0
    )
    chart.click()
    assert p.evaluate("window.bad") is None
    text.fill("```mermaid\nthis is not a diagram\n```")
    click(p, "보내기")
    expect(p.get_by_text("그릴 수 없어 코드로 보여 줘요", exact=False)).to_be_visible()


@pytest.mark.at("AT-02", "AT-45")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_modes(server):
    p, _ = server
    link(p, "다른 주제 고르기")
    role(p, "searchbox", "개념 검색").fill("ml.training_inference")
    p.get_by_role("main").get_by_role("button").first.click()
    expect(p.get_by_text("스팸 메일", exact=False).first).to_be_visible()
    expect(role(p, "checkbox", "답변으로 제출")).to_have_count(0)
    mode = role(p, "combobox", "학습 모드")
    mode.select_option("recall")
    expect(role(p, "checkbox", "답변으로 제출")).to_be_checked()
    mode.select_option("free")
    expect(role(p, "checkbox", "답변으로 제출")).to_have_count(0)
    role(p, "textbox", "학습 입력").fill("모르겠다")
    click(p, "보내기")
    expect(p.get_by_text("모르겠다", exact=True)).to_be_visible()
    expect(p.get_by_text("응답을 생성하지 않습니다", exact=False)).to_have_count(1)
    from backend.app.db.store import transaction

    with transaction() as db:
        assert (
            db.one("select kind from session_messages order by ordinal")["kind"]
            == "reference"
        )
        assert not db.rows("select * from turn_requests") and not db.rows(
            "select * from evaluations"
        )
        assert not db.rows("select * from questions where origin='generated'")


@pytest.mark.at("AT-12", "AT-28")
def test_restart(server):
    import uuid

    p, restart = server
    click(p, "학습 시작")
    expect(p.get_by_text("모의(Mock)", exact=True)).to_be_visible()
    click(p, "이해도 확인")
    expect(role(p, "checkbox", "답변으로 제출")).to_be_checked()
    p.reload()
    expect(role(p, "checkbox", "답변으로 제출")).to_be_checked()
    origin = p.url.split("/#")[0]
    path = origin + "/api/sessions/" + p.url.split("/")[-1]
    post = p.request.post(
        path + "/turns",
        headers={
            "Origin": origin,
            "X-ASL-Token": p.locator('meta[name="asl-token"]').get_attribute("content"),
        },
        data=dict(
            body="재시작 테스트",
            request_id=str(uuid.uuid4()),
            expected_row_version=2,
            fixture="slow",
        ),
    )
    assert post.status == 202
    for _ in range(50):
        t = p.request.get(path + "?include_mock=true").json()["turn"]
        if t["status"] == "streaming":
            break
        time.sleep(0.05)
    assert t["status"] == "streaming"
    restart()
    p.reload()
    expect(p.get_by_text("재시작 테스트", exact=True)).to_have_count(1)
    expect(role(p, "checkbox", "답변으로 제출")).to_be_checked()
    expect(p.get_by_text("응답이 중간에 끊겼습니다", exact=False)).to_be_visible()
    click(p, "다시 시도")
    expect(p.get_by_text("모의(Mock) 응답입니다.", exact=True)).to_be_visible()
    expect(p.get_by_text("재시작 테스트", exact=True)).to_have_count(1)


@pytest.mark.at("AT-20", "AT-73")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_intake(server):
    p, _ = server
    click(p, "학습 시작")
    p.get_by_text("Bridge 및 자료 가져오기", exact=True).click()
    click(p, "ChatGPT에서 공부")
    expect(role(p, "textbox", "Bridge 패킷")).to_have_value(re.compile("bridge_id"))
    role(p, "textbox", "가져올 내용").fill("외부에서 공부한 기록")
    click(p, "미리보기")
    click(p, "가져오고 학습 종료")
    expect(role(p, "button", "이어서 새 세션")).to_be_visible()


@pytest.mark.at("AT-63")
def test_interview(server):
    p, _ = server
    click(p, "학습 시작")
    role(p, "combobox", "학습 모드").select_option("interview")
    for i in range(3):
        expect(role(p, "checkbox", "답변으로 제출")).to_be_checked()
        role(p, "textbox", "학습 입력").fill("면접 답변 " + str(i))
        click(p, "보내기")
        expect(p.get_by_text("면접 답변 " + str(i), exact=True)).to_be_visible()
        expect(role(p, "button", "다음 면접 질문")).to_be_enabled()
        expect(p.get_by_text("모의 평가", exact=False)).to_have_count(0)
        if i < 2:
            click(p, "다음 면접 질문")
    click(p, "학습 종료")
    link(p, "요약 보기")
    expect(p.get_by_text("모의 평가", exact=False).first).to_be_visible()


@pytest.mark.at("AT-70")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_delete(server):
    p, _ = server
    click(p, "학습 시작")
    click(p, "학습 종료")
    link(p, "요약 보기")
    warnings = []

    def confirm(dialog):
        warnings.append(dialog.message)
        dialog.accept()

    p.once("dialog", confirm)
    click(p, "세션 삭제")
    expect(
        p.get_by_text("학습을 시작하면 여기에 기록이 쌓입니다.", exact=True)
    ).to_be_visible()
    assert "원격" in warnings[0] and "Git" in warnings[0]


@pytest.mark.at("AT-24", "AT-66")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_discover(server):
    p, _ = server
    click(p, "학습 시작")
    role(p, "textbox", "학습 입력").fill("왜 락을 써야 할까?")
    click(p, "보내기")
    expect(p.get_by_text("왜 락을 써야 할까?", exact=True)).to_be_visible()
    click(p, "학습 종료")
    expect(role(p, "link", "요약 보기")).to_be_visible()
    link(p, "학습 기록")
    role(p, "combobox", "모드 필터").select_option("free")
    click(p, "필터 적용")
    expect(
        p.get_by_text("학습을 시작하면 여기에 기록이 쌓입니다.", exact=True)
    ).to_be_visible()
    p.keyboard.press("Control+k")
    role(p, "searchbox", "통합 검색").fill("왜 락을")
    role(p, "combobox", "검색 범위").select_option("message")
    p.get_by_role("main").get_by_role("link").first.click()
    expect(p.get_by_text("학습 요약", exact=True)).to_be_visible()
    p.get_by_role("heading", name="프로세스와 스레드").get_by_role("link").click()
    # "답변 기록" exists only on the concept page: wait for it before the rest
    for h in ("답변 기록", "학습 목표", "누적 노트", "복습 카드", "관련 학습"):
        expect(role(p, "heading", h)).to_be_visible()
    expect(p.get_by_text("버전 1", exact=False).first).to_be_visible()


@pytest.mark.at("AT-75")
def test_budget(server, monkeypatch):
    p, restart = server
    link(p, "설정")
    expect(p.locator("option[value=native]")).to_be_disabled()
    expect(p.get_by_text("추가 크레딧", exact=False)).to_be_visible()
    monkeypatch.setenv("ASL_MOCK_VERIFIED", "1")
    monkeypatch.setenv("ASL_MOCK_BUDGET", "0")
    restart()
    p.reload()
    expect(p.get_by_text("검증 완료 모의(Mock)", exact=False)).to_be_visible()
    link(p, "오늘")
    click(p, "자유 질문")
    role(p, "textbox", "학습 입력").fill("한도 확인")
    click(p, "보내기")
    expect(p.get_by_text("일일 한도로", exact=False)).to_be_visible()
    expect(p.get_by_text("한도 확인", exact=True)).to_be_visible()


@pytest.mark.at("AT-11", "AT-42")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_lab(server):
    p, _ = server
    p.set_default_timeout(6000)
    link(p, "실습 기록")
    p.get_by_text("실험 추가", exact=True).click()
    p.get_by_label("기록 제목").first.fill("동시성 실험")
    p.get_by_label("실제 결과").first.fill("예상과 달랐다")
    p.get_by_label("실험 결과").first.select_option("mismatched")
    click(p, "실험 저장")
    p.get_by_text("동시성 실험", exact=False).first.click()
    expect(p.get_by_text("실제 결과 예상과 달랐다", exact=True)).to_be_visible()
    p.get_by_text("산출물 추가", exact=True).click()
    p.get_by_label("산출물 제목").fill("측정 기록")
    p.locator("input[type=file]").set_input_files(
        {"name": "output.txt", "mimeType": "text/plain", "buffer": b"result"}
    )
    click(p, "산출물 저장")
    link(p, "측정 기록")
    expect(p.get_by_text("result", exact=True)).to_be_visible()


@pytest.mark.at("AT-37")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_velog(server):
    p, _ = server
    p.set_default_timeout(6000)
    click(p, "학습 시작")
    role(p, "textbox", "학습 입력").fill(
        "프로세스와 스레드는 어떤 자원을 공유하는지 궁금합니다."
    )
    click(p, "보내기")
    expect(
        p.get_by_text("프로세스와 스레드는 어떤 자원을", exact=False)
    ).to_be_visible()
    link(p, "TIL")
    click(p, "TIL 작성")
    click(p, "Velog용 복사")
    p.context.grant_permissions(["clipboard-read", "clipboard-write"])
    click(p, "태그 복사")
    expect(p.get_by_text("복사했습니다.", exact=True)).to_be_visible()
    assert "프로세스" in p.evaluate("navigator.clipboard.readText()")
    with p.expect_download() as dl:
        click(p, "다운로드")
    assert "## 다룬 개념" in dl.value.path().read_text(encoding="utf8")


@pytest.mark.at("AT-60")
@pytest.mark.parametrize("server", ["offline"], indirect=True)
def test_full_day(server, tmp_path):
    from test_publish import cli

    p, _ = server
    p.set_default_timeout(10000)
    root = tmp_path / "journal"
    remote = tmp_path / "private.git"
    root.mkdir()
    cli(root, "init", "-b", "main")
    cli(root, "config", "user.name", "fixture")
    cli(root, "config", "user.email", "fixture@example.invalid")
    cli(root, "commit", "--allow-empty", "-m", "initial")
    cli(tmp_path, "clone", "--bare", str(root), str(remote))
    cli(root, "remote", "add", "origin", str(remote))
    initial = cli(remote, "rev-parse", "main")
    link(p, "설정")
    p.get_by_text("하루 마감과 Git 설정", exact=True).click()
    for name, value in [
        ("일지 저장 폴더", tmp_path),
        ("Git 작업 폴더", root),
        ("원격 주소", remote),
        ("브랜치", "main"),
    ]:
        role(p, "textbox", name).fill(str(value))
    click(p, "일지 설정 저장")
    expect(p.get_by_text("일지 설정을 저장했습니다.")).to_be_visible()
    link(p, "오늘")
    click(p, "학습 시작")
    role(p, "textbox", "학습 입력").fill(
        "프로세스가 사용하는 자원은 어떤 방식으로 분리하나요?"
    )
    click(p, "보내기")
    expect(p.get_by_text("프로세스가 사용하는 자원은", exact=False)).to_be_visible()
    click(p, "학습 종료")
    expect(role(p, "link", "요약 보기")).to_be_visible()
    link(p, "실습 기록")
    p.get_by_text("실험 추가", exact=True).click()
    role(p, "textbox", "기록 제목").fill("자원 공유 실험")
    p.locator('select[name="concept_ids"]').first.select_option("cs.process_thread")
    click(p, "실험 저장")
    expect(p.get_by_text("자원 공유 실험", exact=False).first).to_be_visible()
    link(p, "오늘")
    click(p, "오늘 마치기")
    expect(p.locator(".paper")).to_contain_text("자원 공유 실험")
    expect(role(p, "button", "공개 발행")).to_have_count(0)
    click(p, "커밋")
    expect(p.get_by_text("Git · 커밋 완료", exact=True)).to_be_visible()
    assert (
        cli(remote, "rev-parse", "main") == initial
        and cli(root, "rev-list", "--count", "HEAD") == "2"
    )
    assert len(list((root / "til").rglob("*.md"))) == 1
    assert len(p.request.get(p.url.split("/#")[0] + "/api/til").json()["items"]) == 1
    link(p, "개념 지도")
    p.get_by_role("main").get_by_role(
        "link", name="프로세스와 스레드", exact=True
    ).click()
    p.get_by_role("main").get_by_role("link", name=re.compile("TIL$")).click()
    expect(p.locator(".paper")).to_contain_text("사용자 보고")
