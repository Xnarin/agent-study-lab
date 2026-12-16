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
        return data["output"]
