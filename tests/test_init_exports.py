import importlib


def test_init_has_version() -> None:
    if 'changeloglint':
        mod = importlib.import_module('changeloglint')
        assert hasattr(mod, '__version__')
