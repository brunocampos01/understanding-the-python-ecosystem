r"""
Insert values into a binary search tree (BST), in the given order, and
find the level of each value. The root is at level 1.

Example: inserting (30, 15, 10, 25, 50)

          30          level 1
        /    \
      15      50      level 2
     /  \
   10    25           level 3

levels = (1, 2, 3, 3, 2)
"""


class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def generate_levels(tree):
    """
    Insert each value into a BST and return the level of each one.

    Smaller values go to the left, other values go to the right.

    Args:
        tree: The values, in insertion order. The first one is the root.
    Returns:
        A tuple with the level of each value, in the same order.
    """
    root = None
    levels = []

    for value in tree:
        if root is None:
            root = Node(value)
            levels.append(1)
            continue

        parent, level = root, 2
        while True:
            if value < parent.value:
                if parent.left is None:
                    parent.left = Node(value)
                    break
                parent = parent.left
            else:
                if parent.right is None:
                    parent.right = Node(value)
                    break
                parent = parent.right
            level += 1

        levels.append(level)

    return tuple(levels)


def validate_tree(stack_levels, tree_levels):
    """
    Validate whether the computed levels match the expected levels.
    """
    is_valid = tuple(stack_levels) == tuple(tree_levels)
    print(f"levels = {stack_levels}, expected = {tree_levels} -> {is_valid}")
    return is_valid


def main():
    # (values in insertion order, expected level of each value)
    tests = [
        ((), ()),
        ((2, 1, 3), (1, 2, 2)),
        ((30, 15, 10, 25, 50), (1, 2, 3, 3, 2)),
        # invalid: the right levels are (1, 2, 3, 3, 2, 3, 4)
        ((8, 5, 3, 6, 9, 10, 13), (1, 2, 3, 3, 4, 2, 3)),
    ]

    for tree, tree_levels in tests:
        print(f"tree = {tree}")
        validate_tree(generate_levels(tree), tree_levels)


if __name__ == "__main__":
    main()
