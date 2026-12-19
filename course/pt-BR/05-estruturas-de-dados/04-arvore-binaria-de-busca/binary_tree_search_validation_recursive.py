import math


class Tree:
    def __init__(self):
        self.left = None
        self.right = None
        self.i = None


def initialize_tree_a():
    r"""
      2
     / \
    1   3
    """
    root = Tree()
    root.i = 2

    node1 = Tree()
    node1.i = 1

    node2 = Tree()
    node2.i = 3

    root.left = node1
    root.right = node2

    return root


def initialize_tree_b():
    r"""
    Is this a binary tree, or a binary search tree?
    B: Is not a BST (7 > 6, but 7 is in the left subtree of 6)
          6
        /   \
       4     10
      / \      \
     1   7      12
    """
    root = Tree()
    root.i = 6

    node1 = Tree()
    node1.i = 4

    node2 = Tree()
    node2.i = 10

    node3 = Tree()
    node3.i = 1

    node4 = Tree()
    node4.i = 7

    node5 = Tree()
    node5.i = 12

    root.left = node1
    root.right = node2

    node1.left = node3
    node1.right = node4

    node2.right = node5

    return root


def print_tree(node, level):
    print(str(node.i) + "| level " + str(level))
    if node.left is not None:
        print_tree(node.left, level + 1)
    if node.right is not None:
        print_tree(node.right, level + 1)


def validation_tree(node, mini=-math.inf, maxi=math.inf):
    """
    Function to validate if tree is a valid BST.

    - Each node must be inside the (mini, maxi] range set by its parents.
    - If going left, the max becomes the parent node.
    - If going right, the min becomes the parent node.

    The default range is unbounded, so any value fits at the root.
    """
    if node is None:
        return True

    print("Validation node:", node.i)

    if node.i <= mini or node.i > maxi:
        print("Tree not valid in node =", node.i)
        return False

    return (validation_tree(node.left, mini, node.i)
            and validation_tree(node.right, node.i, maxi))


def main():
    print("Tree A")
    print_tree(initialize_tree_a(), 0)
    result_a = validation_tree(initialize_tree_a())
    print(f"Tree A valid: {result_a}")

    print("\nTree B")
    print_tree(initialize_tree_b(), 0)
    result_b = validation_tree(initialize_tree_b())
    print(f"Tree B valid: {result_b}")


if __name__ == "__main__":
    main()
