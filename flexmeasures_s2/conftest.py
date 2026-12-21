import pytest

from flexmeasures.app import create as create_flexmeasures_app
from flexmeasures.conftest import (  # noqa F401
    db,
    fresh_db,
)  # Use these fixtures to rely on the FlexMeasures database.

# There might be others in flexmeasures/conftest you want to also re-use


@pytest.fixture(scope="session")
def app():
    print("APP FIXTURE")

    # Load this plugin by its package name, as installed:
    # FlexMeasures v1.2 refuses a plugin entry spelled out as a file path that does not exist, such as "../flexmeasures_s2".
    test_app = create_flexmeasures_app(env="testing", plugins=["flexmeasures_s2"])

    # Establish an application context before running the tests.
    ctx = test_app.app_context()
    ctx.push()

    yield test_app

    ctx.pop()

    print("DONE WITH APP FIXTURE")
