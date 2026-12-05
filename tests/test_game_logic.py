import unittest

from game_logic import Bouquet, Customer, CustomerState, FLOWERS
from order_checker import check_order


class GameLogicTests(unittest.TestCase):
    def setUp(self):
        self.customer = Customer(
            name="Maya", occasion="Birthday", request="A sunflower bouquet",
            required_flowers=["Sunflower"], preferred_colors=["yellow"],
            style="cheerful", budget=28, x=0, y=0, desk_target=(10, 0),
            door_target=(0, 0), speed=10,
        )
        self.sunflower = next(f for f in FLOWERS if f.name == "Sunflower")
        self.rose = next(f for f in FLOWERS if f.name == "Rose")

    def test_customer_enters_waits_then_leaves(self):
        self.customer.update(1)
        self.assertEqual(self.customer.state, CustomerState.WAITING)
        self.assertTrue(self.customer.complete_order())
        self.customer.update(1)
        self.assertEqual(self.customer.state, CustomerState.GONE)

    def test_full_match_is_perfect_score(self):
        bouquet = Bouquet()
        bouquet.add(self.sunflower)
        bouquet.add(self.sunflower)
        result = check_order(self.customer, bouquet, seconds_left=45)
        self.assertTrue(result["accepted"])
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["stars"], 3)
        self.assertEqual(result["tip"], 8)

    def test_two_stems_required(self):
        bouquet = Bouquet()
        bouquet.add(self.sunflower)
        self.assertFalse(check_order(self.customer, bouquet, 45)["accepted"])

    def test_over_budget_does_not_earn_budget_points(self):
        bouquet = Bouquet()
        for _ in range(4):
            bouquet.add(self.rose)
        over_budget = check_order(self.customer, bouquet, 45)["score"]
        self.customer.budget = bouquet.cost
        within_budget = check_order(self.customer, bouquet, 45)["score"]
        self.assertEqual(within_budget - over_budget, 15)

    def test_color_points_require_more_than_half(self):
        bouquet = Bouquet([self.sunflower, self.rose])
        half_matching = check_order(self.customer, bouquet, 45)["score"]
        bouquet.flowers[1] = self.sunflower
        all_matching = check_order(self.customer, bouquet, 45)["score"]
        self.assertEqual(all_matching - half_matching, 20)

    def test_romantic_style_requires_three_stems(self):
        self.customer.style = "romantic"
        self.customer.required_flowers = ["Rose"]
        self.customer.preferred_colors = ["red"]
        bouquet = Bouquet([self.rose, self.rose])
        two = check_order(self.customer, bouquet, 45)["score"]
        bouquet.add(self.rose)
        three = check_order(self.customer, bouquet, 45)["score"]
        self.assertEqual(three - two, 15)

    def test_catalog_has_meanings(self):
        self.assertEqual(len(FLOWERS), 8)
        self.assertTrue(all(flower.meaning for flower in FLOWERS))


if __name__ == "__main__":
    unittest.main()
