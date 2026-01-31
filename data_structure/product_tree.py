from typing import Optional, List
import json


class AVLNode:
    def __init__(self, product):
        self.product = product
        self.key = product.product_id  # Key for sorting
        self.left: Optional['AVLNode'] = None
        self.right: Optional['AVLNode'] = None
        self.height = 1


class ProductTree:
    def __init__(self):
        self.root: Optional[AVLNode] = None
        self._size = 0

    # Insert new product
    def insert(self, product) -> bool:
        if self.search(product.product_id) is not None:
            return False
        self.root = self._insert(self.root, product)
        self._size += 1
        return True

    # Search product by ID
    def search(self, product_id: int):
        node = self._search(self.root, product_id)
        return node.product if node else None

    # Delete product by ID
    def delete(self, product_id: int) -> bool:
        if self.search(product_id) is None:
            return False
        self.root = self._delete(self.root, product_id)
        self._size -= 1
        return True

    # Get all products in ascending order
    def get_all_products(self) -> List:
        result = []
        self._inorder_traversal(self.root, result)
        return result

    def size(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self.root is None

    # Get node height
    def _height(self, node: Optional[AVLNode]) -> int:
        return node.height if node else 0

    # Calculate balance factor
    def _balance_factor(self, node: AVLNode) -> int:
        return self._height(node.left) - self._height(node.right)

    # Update node height
    def _update_height(self, node: AVLNode):
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    # Right rotation
    def _rotate_right(self, y: AVLNode) -> AVLNode:
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        self._update_height(y)
        self._update_height(x)
        return x

    # Left rotation
    def _rotate_left(self, x: AVLNode) -> AVLNode:
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        self._update_height(x)
        self._update_height(y)
        return y

    # Balance the node
    def _balance(self, node: AVLNode, key: int) -> AVLNode:
        self._update_height(node)
        balance = self._balance_factor(node)

        # Left Left case
        if balance > 1 and key < node.left.key:
            return self._rotate_right(node)

        # Right Right case
        if balance < -1 and key > node.right.key:
            return self._rotate_left(node)

        # Left Right case
        if balance > 1 and key > node.left.key:
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        # Right Left case
        if balance < -1 and key < node.right.key:
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    # Recursive insert
    def _insert(self, node: Optional[AVLNode], product) -> AVLNode:
        if node is None:
            return AVLNode(product)

        if product.product_id < node.key:
            node.left = self._insert(node.left, product)
        elif product.product_id > node.key:
            node.right = self._insert(node.right, product)
        else:
            return node  # Duplicate key

        return self._balance(node, product.product_id)

    # Recursive search
    def _search(self, node: Optional[AVLNode], key: int) -> Optional[AVLNode]:
        if node is None or node.key == key:
            return node

        if key < node.key:
            return self._search(node.left, key)
        return self._search(node.right, key)

    # Find minimum node
    def _min_value_node(self, node: AVLNode) -> AVLNode:
        current = node
        while current.left:
            current = current.left
        return current

    # Recursive delete
    def _delete(self, node: Optional[AVLNode], key: int) -> Optional[AVLNode]:
        if node is None:
            return None

        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            # Node with one child or no child
            if node.left is None:
                return node.right
            elif node.right is None:
                return node.left

            # Node with two children
            temp = self._min_value_node(node.right)
            node.key = temp.key
            node.product = temp.product
            node.right = self._delete(node.right, temp.key)

        if node is None:
            return node

        return self._balance(node, key)

    # Inorder traversal
    def _inorder_traversal(self, node: Optional[AVLNode], result: List):
        if node:
            self._inorder_traversal(node.left, result)
            result.append(node.product)
            self._inorder_traversal(node.right, result)

    # Find product with minimum ID
    def find_min(self):
        if self.root is None:
            return None

        current = self.root
        while current.left:
            current = current.left
        return current.product

    # Find product with maximum ID
    def find_max(self):
        if self.root is None:
            return None

        current = self.root
        while current.right:
            current = current.right
        return current.product

    # Search products in ID range
    def range_search(self, min_id: int, max_id: int) -> List:
        result = []
        self._range_search(self.root, min_id, max_id, result)
        return result

    def _range_search(self, node: Optional[AVLNode], min_id: int, max_id: int, result: List):
        if node is None:
            return

        if min_id < node.key:
            self._range_search(node.left, min_id, max_id, result)

        if min_id <= node.key <= max_id:
            result.append(node.product)

        if max_id > node.key:
            self._range_search(node.right, min_id, max_id, result)

    def get_height(self) -> int:
        return self._height(self.root)

    # Validate AVL tree property
    def validate_avl(self) -> bool:
        return self._validate_avl(self.root)

    def _validate_avl(self, node: Optional[AVLNode]) -> bool:
        if node is None:
            return True

        balance = self._balance_factor(node)
        if abs(balance) > 1:
            return False

        return (self._validate_avl(node.left) and self._validate_avl(node.right))

    # Print tree structure
    def print_tree(self):
        if self.root is None:
            print("Tree is empty")
            return

        print("\n" + "=" * 40)
        print("AVL Tree Structure:")
        print("=" * 40)

        lines = self._build_tree_display(self.root, "", True, [])
        for line in lines:
            print(line)

        print(f"\nCount = {self.size()}, Height = {self.get_height()}")

    def _build_tree_display(self, node: Optional[AVLNode], prefix: str, is_left: bool, lines: List[str]) -> List[str]:
        if node is None:
            return lines

        node_str = f"[{node.key}]"
        line = prefix + ("└── " if is_left else "┌── ") + node_str
        lines.append(line)

        new_prefix = prefix + ("    " if is_left else "│   ")

        if node.right:
            self._build_tree_display(node.right, new_prefix, False, lines)
        if node.left:
            self._build_tree_display(node.left, new_prefix, True, lines)

        return lines

    # Save to JSON file
    def save_to_file(self, filename: str = "storage/products_tree.json"):
        products = self.get_all_products()
        data = [p.to_dict() for p in products]

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"Saved {len(data)} products")

    # Load from JSON file
    def load_from_file(self, filename: str = "storage/products_tree.json"):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.root = None
            self._size = 0

            for item in data:
                from models.product import Product
                product = Product.from_dict(item)
                self.insert(product)

            print(f"Loaded {len(data)} products")
        except FileNotFoundError:
            print("File not found")
        except json.JSONDecodeError:
            print("JSON decode error")
