from app.services.skill_extractor import extract_skills


def test_skill_aliases():
    full_name = extract_skills(
        "Experience in Natural Language Processing"
    )
    abbreviation = extract_skills(
        "Experience in NLP"
    )

    print("Full name:", full_name)
    print("Abbreviation:", abbreviation)

    assert full_name == abbreviation, "Skill alias mismatch"
    assert len(full_name) > 0, "No skill detected"

    print("Skill alias test passed")


if __name__ == "__main__":
    test_skill_aliases()