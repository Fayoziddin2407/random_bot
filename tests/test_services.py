import unittest

from services import parse_names, split_names


class ServiceTests(unittest.TestCase):
    def test_parse_names_supports_lines_commas_and_semicolons(self) -> None:
        self.assertEqual(
            parse_names("Ali, Vali\nHasan;Husan"),
            ["Ali", "Vali", "Hasan", "Husan"],
        )

    def test_split_names_keeps_every_name_once(self) -> None:
        names = ["Ali", "Vali", "Hasan", "Husan", "Aziz"]
        groups = split_names(names, 3)

        flattened = [name for group in groups for name in group]
        self.assertCountEqual(flattened, names)
        self.assertEqual(len(flattened), len(names))
        self.assertEqual(len(groups), 3)


if __name__ == "__main__":
    unittest.main()
