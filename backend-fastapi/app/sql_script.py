from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine


def split_sql(script: str) -> list[str]:
    statements: list[str] = []
    buffer: list[str] = []
    for line in script.splitlines():
        if line.strip().startswith("--"):
            continue
        buffer.append(line)
        if line.rstrip().endswith(";"):
            statement = "\n".join(buffer).strip()
            buffer = []
            if statement and statement != ";":
                statements.append(statement)
    tail = "\n".join(buffer).strip()
    if tail:
        statements.append(tail)
    return statements


def execute_script(target: Engine | Connection, script: str) -> None:
    statements = split_sql(script)

    def _run(connection: Connection) -> None:
        for statement in statements:
            connection.execute(text(statement))

    if isinstance(target, Engine):
        with target.begin() as connection:
            _run(connection)
    else:
        _run(target)
