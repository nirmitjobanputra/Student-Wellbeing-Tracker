from faker import Faker

def test_faker_setup():
    fake = Faker()
    name = fake.name()
    assert isinstance(name, str)
    assert len(name) > 0

def test_basic_math():
    assert 1 + 1 == 2
