
def test_addition():
    assert 10 + 20 == 30


def test_project_name():
    assert "EcoScrap".lower() == "ecoscrap"


def test_scrap_categories():
    categories = ["Plastic", "Paper", "Metal", "Glass", "E-waste"]

    assert "Plastic" in categories
    assert "Paper" in categories
    assert len(categories) == 5
