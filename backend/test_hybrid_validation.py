import unittest

from app.services.hybrid_matcher import calculate_hybrid_match


class TestHybridValidation(unittest.TestCase):

    def test_missing_skill(self):
        result = calculate_hybrid_match(
            "I know Python and SQL.",
            "We need Python, SQL and Docker."
        )

        self.assertIn("Python", result["skill_gap"]["matched_skills"])
        self.assertIn("SQL", result["skill_gap"]["matched_skills"])
        self.assertIn("Docker", result["skill_gap"]["missing_skills"])

    def test_empty_resume(self):
        with self.assertRaises(ValueError):
            calculate_hybrid_match("", "We need Python.")

    def test_empty_job_description(self):
        with self.assertRaises(ValueError):
            calculate_hybrid_match("I know Python.", "")

    def test_unrecognized_job_skills(self):
        with self.assertRaises(ValueError):
            calculate_hybrid_match(
                "I know Python.",
                "We need a friendly and hardworking person."
            )

    def test_score_range(self):
        result = calculate_hybrid_match(
            "I know Python and SQL.",
            "We need Python, SQL and Docker."
        )

        self.assertGreaterEqual(result["hybrid_percentage"], 0)
        self.assertLessEqual(result["hybrid_percentage"], 100)


if __name__ == "__main__":
    unittest.main()