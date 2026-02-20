import unittest
import pytest

# useful for debugging
# from ipydex import IPS, activate_ips_on_exception
# activate_ips_on_exception()
# see also https://github.com/cknoll/ipydex?tab=readme-ov-file#ipydex-usage-in-unittests-using-pytest


class TestCore(unittest.TestCase):
    def setUp(self):
        # put generic setup code here
        pass

    # recommendation: number your tests to achieve predictable ordering
    def test_010_core(self):
        pass


def test_020_api_call(request):
    """Dummy test that only runs when --allow-api-calls is provided."""
    allow_api_calls = request.config.getoption("--allow-api-calls")
    if not allow_api_calls:
        pytest.skip("API calls skipped by default")
    assert allow_api_calls is True
