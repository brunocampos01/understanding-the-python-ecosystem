import threading
import unittest

from exercises.multithreading.app.pick_and_clean_fruit import (
    Basket,
    Cleaner,
    Farm,
    Picker,
    Tree,
)

# Zero work time and a tiny log interval keep every test well under a second.
NO_WAIT = (0, 0)


def quiet(_message):
    pass


def fast_farm(fruits):
    return Farm(
        fruits=fruits,
        pick_seconds=NO_WAIT,
        clean_seconds=NO_WAIT,
        poll_seconds=0.001,
    )


class TestTree(unittest.TestCase):

    def test_pick_fruit(self):
        tree = Tree(10)
        for _ in range(10):
            self.assertTrue(tree.pick_fruit())
        self.assertFalse(tree.pick_fruit())

    def test_pick_fruit_empty_tree(self):
        tree = Tree(0)
        self.assertFalse(tree.pick_fruit())


class TestBasket(unittest.TestCase):

    def setUp(self):
        self.basket = Basket()

    def test_add_fruit(self):
        self.basket.add_fruit()
        self.assertEqual(self.basket.fruits, 1)
        self.basket.add_fruit()
        self.assertEqual(self.basket.fruits, 2)

    def test_remove_fruit(self):
        self.basket.fruits = 8

        self.assertTrue(self.basket.remove_fruit())
        self.assertEqual(self.basket.fruits, 7)

    def test_remove_fruit_empty_basket(self):
        self.assertFalse(self.basket.remove_fruit())
        self.assertEqual(self.basket.fruits, 0)


class TestWorkers(unittest.TestCase):

    def test_picker_moves_every_fruit_to_the_dirty_basket(self):
        tree = Tree(5)
        dirty_basket = Basket()
        picker = Picker("farmer1", tree, dirty_basket, seconds=NO_WAIT)

        picker.start()
        picker.join(timeout=5)

        self.assertFalse(picker.is_alive())
        self.assertEqual(tree.fruits, 0)
        self.assertEqual(dirty_basket.fruits, 5)
        self.assertEqual(picker.fruits_handled, 5)

    def test_cleaner_empties_the_dirty_basket_once_picking_is_done(self):
        dirty_basket = Basket()
        dirty_basket.fruits = 4
        clean_basket = Basket()
        picking_done = threading.Event()
        picking_done.set()
        cleaner = Cleaner("cleaner1", dirty_basket, clean_basket,
                          picking_done, seconds=NO_WAIT, poll_seconds=0.001)

        cleaner.start()
        cleaner.join(timeout=5)

        self.assertFalse(cleaner.is_alive())
        self.assertEqual(dirty_basket.fruits, 0)
        self.assertEqual(clean_basket.fruits, 4)
        self.assertEqual(cleaner.fruits_handled, 4)

    def test_cleaner_waits_while_picking_is_not_done(self):
        cleaner = Cleaner("cleaner1", Basket(), Basket(), threading.Event(),
                          seconds=NO_WAIT, poll_seconds=0.001)

        cleaner.start()
        cleaner.join(timeout=0.05)

        self.assertTrue(cleaner.is_alive())
        cleaner.picking_done.set()
        cleaner.join(timeout=5)
        self.assertFalse(cleaner.is_alive())


class TestFarm(unittest.TestCase):

    def test_has_three_pickers_and_three_cleaners_by_default(self):
        farm = Farm()

        self.assertEqual(len(farm.pickers), 3)
        self.assertEqual(len(farm.cleaners), 3)
        self.assertEqual(farm.tree.fruits, 50)

    def test_run_picks_and_cleans_every_fruit(self):
        farm = fast_farm(fruits=50)

        farm.run(log_every=0.001, log=quiet)

        self.assertEqual(farm.tree.fruits, 0)
        self.assertEqual(farm.dirty_basket.fruits, 0)
        self.assertEqual(farm.clean_basket.fruits, 50)
        self.assertEqual(sum(p.fruits_handled for p in farm.pickers), 50)
        self.assertEqual(sum(c.fruits_handled for c in farm.cleaners), 50)

    def test_run_never_loses_fruit(self):
        # Repeat to give a race condition a real chance to show up.
        for _ in range(20):
            farm = fast_farm(fruits=30)
            farm.run(log_every=0.001, log=quiet)
            self.assertEqual(farm.clean_basket.fruits, 30)
            self.assertEqual(farm.dirty_basket.fruits, 0)

    def test_run_with_empty_tree(self):
        farm = fast_farm(fruits=0)

        farm.run(log_every=0.001, log=quiet)

        self.assertEqual(farm.tree.fruits, 0)
        self.assertEqual(farm.dirty_basket.fruits, 0)
        self.assertEqual(farm.clean_basket.fruits, 0)

    def test_run_logs_the_state_of_tree_and_baskets(self):
        farm = fast_farm(fruits=3)
        messages = []

        farm.run(log_every=0.001, log=messages.append)

        self.assertGreaterEqual(len(messages), 2)
        self.assertIn("Tree (3 fruits)", messages[0])
        self.assertIn("Clean basket (3)", messages[-1])


if __name__ == '__main__':
    unittest.main()
