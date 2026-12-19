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


def validation_tree(node):
    """
    Validate whether the tree is a valid BST using a stack.

    - Walk an in-order traversal (left -> node -> right) with a stack.
    - In a BST the in-order traversal is strictly increasing, so each
      popped value must be greater than the previous popped value.
    - Unlike collecting every value in a list first, this only keeps
      the previous value, so it can stop at the first wrong node.
    """
    print("\n---validation tree with stack---")

    stack = []
    previous = None
    current = node

    while current is not None or stack:
        # walk left until leaf
        while current is not None:
            stack.append(current)
            print("push =", current.i)
            current = current.left

        current = stack.pop()
        print("pop =", current.i)

        if previous is not None and current.i <= previous:
            print(f"Tree not valid in node = {current.i} "
                  f"(comes after {previous})")
            return False

        previous = current.i
        current = current.right

    return True


def main():
    print("Tree A")
    print(f"Tree A valid: {validation_tree(initialize_tree_a())}")

    print("\nTree B")
    print(f"Tree B valid: {validation_tree(initialize_tree_b())}")


if __name__ == "__main__":
    main()
