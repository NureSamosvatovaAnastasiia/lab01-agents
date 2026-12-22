from agent.environment import NOT_FOUND, get_inverse_refactoring, lookup_refactoring


def test_existing_refactoring():
    assert lookup_refactoring("extract-method").startswith("extract-method:")


def test_name_is_normalized():
    assert lookup_refactoring("  Move_Method ").startswith("move-method:")


def test_second_edition_alias():
    assert lookup_refactoring("Extract Function").startswith("extract-method:")


def test_unknown_refactoring():
    assert lookup_refactoring("extract-class").startswith(NOT_FOUND)


def test_inverse():
    assert get_inverse_refactoring("Extract Method").endswith("inline-method")


def test_no_verified_inverse():
    assert get_inverse_refactoring("rename-variable").startswith(NOT_FOUND)