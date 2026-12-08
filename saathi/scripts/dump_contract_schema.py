"""Write the contract's JSON schema snapshot to core/tests/contract_schema.json.

Run from inside saathi/ after an agreed contract change:
    python -m scripts.dump_contract_schema

The contract tests compare core/contracts.py against this snapshot, so any
change to the contract shows up as a reviewed diff of the snapshot file.
"""

import json
from pathlib import Path

from core.contracts import contract_json_schema

SNAPSHOT = Path(__file__).resolve().parents[1] / "core" / "tests" / "contract_schema.json"


def render() -> str:
    """The snapshot text: the schema as stable, sorted, indented JSON."""
    return json.dumps(contract_json_schema(), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main() -> None:
    SNAPSHOT.write_text(render(), encoding="utf-8")
    print(f"Wrote {SNAPSHOT}")


if __name__ == "__main__":
    main()
