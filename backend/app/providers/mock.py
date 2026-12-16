class Mock:
    def status(self):
        return "mock"

    def run_turn(self, context, request_id):
        yield "Mock 응답"

    def run_structured(self, kind, data):
        return data

    def cancel(self, request_id):
        pass
