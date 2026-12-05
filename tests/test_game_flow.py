import unittest
from unittest.mock import patch
from types import MethodType, SimpleNamespace

import arcade

from game import CUSTOMER_DATA, PetalPerfectGame
from game_logic import Bouquet, CustomerState


class GameFlowTests(unittest.TestCase):
    def setUp(self):
        self.game = SimpleNamespace()
        for name in ("start_shift", "spawn_customer", "on_key_press", "on_update",
                     "on_draw", "player_hits_solid_furniture"):
            setattr(self.game, name, MethodType(getattr(PetalPerfectGame, name), self.game))
        self.game.bouquet = Bouquet()
        self.game.held_keys = set()
        self.game.show_menu = True
        self.game.game_over = False
        self.game.paused = False

    def test_enter_starts_and_restarts_five_customer_shift(self):
        self.game.on_key_press(arcade.key.ENTER, 0)
        self.assertFalse(self.game.show_menu)
        self.assertEqual(len(self.game.shift_customers), 5)
        self.assertEqual(len({c["name"] for c in self.game.shift_customers}), 5)
        self.assertTrue(all(c in CUSTOMER_DATA for c in self.game.shift_customers))
        self.game.total_score = 100
        self.game.game_over = True
        self.game.on_key_press(arcade.key.ENTER, 0)
        self.assertFalse(self.game.game_over)
        self.assertEqual(self.game.total_score, 0)

    def test_expired_order_awards_no_points(self):
        self.game.start_shift()
        self.game.customer.state = CustomerState.WAITING
        self.game.customer.x, self.game.customer.y = self.game.customer.desk_target
        self.game.time_left = 0.1
        from game_logic import FLOWERS
        self.game.bouquet.flowers = [FLOWERS[0], FLOWERS[0]]
        self.game.on_update(0.2)
        self.assertEqual((self.game.total_score, self.game.total_stars, self.game.total_tips), (0, 0, 0))
        self.assertEqual(self.game.customer.state, CustomerState.LEAVING)

    def test_pause_stops_timer_and_movement_then_resumes(self):
        self.game.start_shift()
        self.game.customer.state = CustomerState.WAITING
        self.game.held_keys.add(arcade.key.W)
        self.game.on_key_press(arcade.key.ESCAPE, 0)
        self.assertTrue(self.game.paused)
        self.assertFalse(self.game.held_keys)
        before = (self.game.time_left, self.game.player_x, self.game.player_y)
        self.game.on_update(5)
        self.assertEqual(before, (self.game.time_left, self.game.player_x, self.game.player_y))
        self.game.on_key_press(arcade.key.ESCAPE, 0)
        self.assertFalse(self.game.paused)
        self.game.on_update(1)
        self.assertEqual(self.game.time_left, before[0] - 1)

    def test_pause_menu_restart_and_main_menu(self):
        self.game.start_shift()
        self.game.total_score = 100
        self.game.on_key_press(arcade.key.ESCAPE, 0)
        self.game.on_key_press(arcade.key.R, 0)
        self.assertFalse(self.game.paused)
        self.assertEqual(self.game.total_score, 0)
        self.game.on_key_press(arcade.key.ESCAPE, 0)
        self.game.on_key_press(arcade.key.M, 0)
        self.assertTrue(self.game.show_menu)
        self.assertFalse(self.game.paused)

    def test_panel_displays_customer_preferences(self):
        self.game.start_shift()
        with patch.object(self.game, "clear", create=True), patch.object(self.game, "draw_background", create=True), \
             patch.object(self.game, "draw_flower_bucket", create=True), patch.object(self.game, "draw_animal", create=True), \
             patch.object(self.game, "draw_hud_card", create=True), \
             patch("arcade.draw_lbwh_rectangle_filled"), patch("arcade.draw_lbwh_rectangle_outline"), \
             patch("arcade.draw_text") as draw_text:
            self.game.on_draw()
        displayed = " ".join(str(call.args[0]) for call in draw_text.call_args_list)
        self.assertIn(self.game.customer.occasion, displayed)
        self.assertIn(self.game.customer.style, displayed)
        for color in self.game.customer.preferred_colors:
            self.assertIn(color, displayed)

    def test_end_screen_message_matches_score(self):
        for score, expected in ((100, "Keep growing"), (300, "blossoming"),
                                (450, "blooming marvelous")):
            self.game.total_score = score
            self.game.total_stars = 0
            self.game.total_tips = 0
            with patch.object(self.game, "clear", create=True), \
                 patch.object(self.game, "draw_animal", create=True), \
                 patch("arcade.draw_lbwh_rectangle_filled"), \
                 patch("arcade.draw_text") as draw_text:
                PetalPerfectGame.draw_end_screen(self.game)
            displayed = " ".join(str(call.args[0]) for call in draw_text.call_args_list)
            self.assertIn(expected, displayed)


if __name__ == "__main__":
    unittest.main()
