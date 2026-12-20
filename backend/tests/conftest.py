import json
import os
import sys
import tempfile
import time
from urllib.parse import urlencode

os.environ["BOT_TOKEN"] = "123456:TEST-TOKEN"
os.environ["DATABASE"] = os.path.join(tempfile.mkdtemp(), "test.sqlite3")
os.environ["STATIC_DIR"] = "/nonexistent"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.telegram import sign  # noqa: E402


def make_init_data(token="123456:TEST-TOKEN", user_id=42, auth_date=None, **extra):
    fields = {"query_id": "AAH", "auth_date": str(int(auth_date or time.time())),
              "user": json.dumps({"id": user_id, "first_name": "Aziz", "username": "aziz", "language_code": "uz"})}
    fields.update(extra)
    fields["hash"] = sign(fields, token)
    return urlencode(fields)
