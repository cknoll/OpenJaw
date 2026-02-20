"""
This file is optional. It serves to configure pytest. In particular it offers the option to use the ipydex
excepthook. This is a mechanism which opens an interactive ipython shell (IPS) in the context where an
exception occurs:

a) failing test
b) code that causes ordinary exception (e.g. DivisionByZero)


This might be very helpful for debugging. However, as this can confuse unprepared users and als is not
helpful e.g. during continuous integration runs it is deactivated by default. To activate IPS set the
appropriate environment variable to "True" via `export PYTEST_IPS=True`.

Note: The env var `NO_IPS_EXCEPTHOOK` is overridden by pytest (see `pytest_exception_interact` below).
In other words: `export NO_IPS_EXCEPTHOOK=True` has no effect for the tests which are affected by this file.

"""

import os
import pytest

# use `export PYTEST_IPS=True` to activate this

if os.getenv("PYTEST_IPS") == "True":
    import ipydex

    def pytest_runtest_setup(item):
        print("This invocation of pytest is customized")

    def pytest_exception_interact(node, call, report):
        ipydex.ips_excepthook(call.excinfo.type, call.excinfo.value, call.excinfo.tb, leave_ut=True)


def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--allow-api-calls",
        action="store_true",
        default=False,
        help="Allow tests that make real API calls",
    )


@pytest.fixture
def allow_api_calls(request):
    """Fixture to check if --allow-api-calls flag is set."""
    return request.config.getoption("--allow-api-calls")
