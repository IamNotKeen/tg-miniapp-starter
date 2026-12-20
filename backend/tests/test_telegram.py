import time

import pytest

from app.telegram import InitDataError, validate
from conftest import make_init_data

TOKEN = "123456:TEST-TOKEN"


def test_valid():
    d = validate(make_init_data(start_param="promo"), TOKEN)
    assert d.user.id == 42 and d.user.username == "aziz" and d.start_param == "promo"


def test_known_vector():
    # computed independently with the algorithm from core.telegram.org
    import hashlib
    import hmac
    data = "auth_date=1700000000\nquery_id=Q\nuser={\"id\":1,\"first_name\":\"A\"}"
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    want = hmac.new(secret, data.encode(), hashlib.sha256).hexdigest()
    from app.telegram import sign
    assert sign({"query_id": "Q", "user": "{\"id\":1,\"first_name\":\"A\"}", "auth_date": "1700000000"}, TOKEN) == want


@pytest.mark.parametrize("bad", [
    "", "hash=abc", make_init_data(token="999:OTHER"),
    make_init_data().replace("aziz", "admin"),
    make_init_data(auth_date=time.time() - 2 * 86400),
])
def test_invalid(bad):
    with pytest.raises(InitDataError):
        validate(bad, TOKEN)


def test_signature_field_is_ignored_in_check():
    assert validate(make_init_data(signature="ed25519-sig"), TOKEN).user.id == 42
