from pytest_bdd import scenarios

# Link the specific feature file (feature files are loaded from the base dir defined in pytest.ini)
scenarios('test.feature')
