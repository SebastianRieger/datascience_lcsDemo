import importlib


def test_import() -> None:
    for name in ("lcs_demo.xcs", "lcs_demo.env"):
        assert importlib.import_module(name)
