"""
Fruit farm simulation with threads.

Pickers move fruit from the tree to the dirty basket. At the same time,
cleaners move fruit from the dirty basket to the clean basket. The
simulation ends when every fruit on the tree is picked and cleaned.
"""
import random
import threading
import time

PICK_SECONDS = (3, 6)
CLEAN_SECONDS = (2, 4)


class Tree:
    def __init__(self, fruits):
        self.fruits = fruits
        self.lock = threading.Lock()

    def pick_fruit(self) -> bool:
        """
        Only one farmer at a time can pick fruit from the tree.

        Returns:
            bool: True if a fruit was picked,
                  False if there are no more fruits left.
        """
        with self.lock:
            if self.fruits > 0:
                self.fruits -= 1
                return True
            return False


class Basket:
    def __init__(self):
        self.fruits = 0
        self.lock = threading.Lock()

    def add_fruit(self):
        with self.lock:
            self.fruits += 1

    def remove_fruit(self) -> bool:
        """
        Returns:
            bool: True if a fruit was removed,
                  False if the basket is empty.
        """
        with self.lock:
            if self.fruits > 0:
                self.fruits -= 1
                return True
            return False


class Picker(threading.Thread):
    def __init__(self, name, tree, dirty_basket, seconds=PICK_SECONDS):
        """
        A farmer who picks fruit from the tree into the dirty basket,
        one fruit at a time, until the tree is empty.

        Args:
            name (str): The name of the farmer.
            tree (Tree): The tree to pick fruit from.
            dirty_basket (Basket): The basket to put picked fruit in.
            seconds (tuple): Minimum and maximum time to pick one fruit.
        """
        super().__init__(name=name)
        self.tree = tree
        self.dirty_basket = dirty_basket
        self.seconds = seconds
        self.fruits_handled = 0

    def run(self):
        while self.tree.pick_fruit():
            time.sleep(random.uniform(*self.seconds))
            self.dirty_basket.add_fruit()
            self.fruits_handled += 1


class Cleaner(threading.Thread):
    def __init__(self, name, dirty_basket, clean_basket, picking_done,
                 seconds=CLEAN_SECONDS, poll_seconds=0.1):
        """
        A farmer who cleans fruit from the dirty basket into the clean
        basket, until picking is done and the dirty basket is empty.

        Args:
            name (str): The name of the farmer.
            dirty_basket (Basket): The basket to take dirty fruit from.
            clean_basket (Basket): The basket to put cleaned fruit in.
            picking_done (threading.Event): Set when no picker can add
                more fruit to the dirty basket.
            seconds (tuple): Minimum and maximum time to clean one fruit.
            poll_seconds (float): How long to wait for a new fruit when
                the dirty basket is empty.
        """
        super().__init__(name=name)
        self.dirty_basket = dirty_basket
        self.clean_basket = clean_basket
        self.picking_done = picking_done
        self.seconds = seconds
        self.poll_seconds = poll_seconds
        self.fruits_handled = 0

    def run(self):
        while True:
            # Read the event BEFORE looking in the basket. If picking was
            # already done, an empty basket means no fruit can still come.
            # Reading it after could miss the last fruit added in between.
            picking_done = self.picking_done.is_set()

            if self.dirty_basket.remove_fruit():
                time.sleep(random.uniform(*self.seconds))
                self.clean_basket.add_fruit()
                self.fruits_handled += 1
            elif picking_done:
                return
            else:
                time.sleep(self.poll_seconds)


class Farm:
    def __init__(self, fruits=50, pickers=3, cleaners=3,
                 pick_seconds=PICK_SECONDS, clean_seconds=CLEAN_SECONDS,
                 poll_seconds=0.1):
        self.tree = Tree(fruits)
        self.dirty_basket = Basket()
        self.clean_basket = Basket()
        self.picking_done = threading.Event()

        self.pickers = [
            Picker(f"farmer{i}", self.tree, self.dirty_basket, pick_seconds)
            for i in range(1, pickers + 1)
        ]
        self.cleaners = [
            Cleaner(f"cleaner{i}", self.dirty_basket, self.clean_basket,
                    self.picking_done, clean_seconds, poll_seconds)
            for i in range(1, cleaners + 1)
        ]

    def status(self) -> str:
        return (f"{time.strftime('%Y-%m-%d %H:%M:%S')} "
                f"Tree ({self.tree.fruits} fruits) "
                f"- Dirty basket ({self.dirty_basket.fruits}) "
                f"- Clean basket ({self.clean_basket.fruits})")

    def _signal_when_picking_is_done(self):
        for picker in self.pickers:
            picker.join()
        self.picking_done.set()

    def run(self, log_every=1.0, log=print):
        """Run the simulation and log the farm status every log_every seconds."""
        log(self.status())

        workers = self.pickers + self.cleaners
        for worker in workers:
            worker.start()
        threading.Thread(target=self._signal_when_picking_is_done,
                         daemon=True).start()

        while any(worker.is_alive() for worker in workers):
            time.sleep(log_every)
            log(self.status())


def main():
    Farm().run()


if __name__ == '__main__':
    main()
