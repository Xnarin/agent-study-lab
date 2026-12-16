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
            return data["output"]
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
