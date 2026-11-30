class ContextHandler:
    def __init__(self):
        self.context: list[dict[str, str]] = []

    async def add_context(self, context: dict[str, str]):
        self.context.append(context)

    async def get_context(self) -> list[dict[str, str]]:
        return self.context


