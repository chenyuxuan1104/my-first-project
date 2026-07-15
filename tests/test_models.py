from miaoji_client.models import Cat


def test_cat_from_nested_position():
    cat = Cat.from_json({"id": 1, "name": "小白", "position": {"x": 10, "y": 20}})
    assert cat.id == 1
    assert cat.x == 10
    assert cat.y == 20
