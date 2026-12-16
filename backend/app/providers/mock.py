import time

from backend.app.domain.enums import VALUES


class Failure(Exception):
    pass


class Offline:
    def status(self):
        return "offline"

    def run_turn(self, context, request_id):
        raise Failure("unsupported")

    def run_structured(self, kind, data):
        raise Failure("unsupported")

    def cancel(self, request_id):
        pass


class Mock(Offline):
    def status(self):
        return "mock"

    def run_turn(self, context, request_id):
        fixture = context.get("fixture")
        if fixture in VALUES["provider_error"] and fixture not in (
            "timeout",
            "interrupted",
        ):
            raise Failure(fixture)
        yield "모의(Mock) "
        time.sleep(8 if fixture == "slow" else 0.04)
        if fixture in ("timeout", "interrupted"):
            raise Failure(fixture)
        yield "응답입니다."

    def run_structured(self, kind, data):
        fixture = data.get("fixture")
        if fixture in VALUES["provider_error"]:
            raise Failure(fixture)
        if fixture == "invalid":
            return "{"
        if kind != "evaluate":
            if "output" in data:
                return data["output"]
            if kind == "generate_question":
                return data["question"]
            if kind == "summarize_session":
                return dict(
                    markdown="모의 세션 요약",
                    concept_ids=data["concept_ids"],
                    unresolved=[],
                )
            if kind == "propose_note":
                return dict(markdown="모의 개념 노트", changes_ko="모의 변경")
            if kind == "compose_til":
                return dict(title="모의 기록", tags=[], markdown="모의 기록")
            raise Failure("unsupported")
        wrong = "cs.async_concurrency.m.concurrency_equals_parallelism"
        hit = wrong in data["known"] and "병렬" in data["answer"]
        rows = [
            dict(
                objective_id=o["id"],
                verdict="incorrect" if hit else "unassessed",
                quote=data["answer"],
            )
            for o in data["objectives"]
        ]
        if fixture == "overgrade":
            for row in rows:
                row["verdict"] = "correct"
        if fixture == "bad_quote":
            rows[0]["quote"] = "not in answer"
        if fixture == "bad_id":
            rows[0]["objective_id"] = "invalid"
        return dict(
            schema_version=1,
            objectives=rows,
            misconception_ids=[wrong] if hit else [],
            feedback_ko="모의 평가",
        )
