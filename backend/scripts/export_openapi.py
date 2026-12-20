import json
from pathlib import Path

from app.main import app

output = Path(__file__).resolve().parents[2] / "openapi.json"
output.write_text(
    json.dumps(app.openapi(), ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
print(f"OpenAPI schema exported to {output}")
