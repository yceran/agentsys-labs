def test_greets_lab(main):
    assert main.greeting("lab") == "Hello, lab!", f"got {main.greeting('lab')!r}"


def test_greets_any_name(main):
    assert main.greeting("Ada") == "Hello, Ada!", "the name must come from the argument"
