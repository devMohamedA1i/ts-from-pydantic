from dev_ts_from_pydantic import generate_typescript
from dev_ts_from_pydantic.cli import main

SOURCE = (
    "from typing import Literal, Optional\n"
    "\n"
    "class Address:\n"
    "    city: str\n"
    "    zip: Optional[str] = None\n"
    "\n"
    "class ClickedEvent:\n"
    "    kind: Literal['click']\n"
    "    x: float\n"
    "\n"
    "class ViewedEvent:\n"
    "    kind: Literal['view']\n"
    "    url: str\n"
    "\n"
    "class User:\n"
    "    id: int\n"
    "    address: Address\n"
    "    tags: list[str]\n"
)


def test_generates_interfaces_and_union():
    ts = generate_typescript(SOURCE)
    assert "export interface User {" in ts
    assert "address: Address;" in ts
    assert "tags: string[];" in ts
    assert "zip?: string | null;" in ts
    assert "export type KindEvent = ClickedEvent | ViewedEvent;" in ts


def test_cli(tmp_path, capsys):
    source = tmp_path / "models.py"
    source.write_text(SOURCE)
    assert main([str(source)]) == 0
    assert "interface Address" in capsys.readouterr().out
