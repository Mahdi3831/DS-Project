from typing import Optional, List
import json


class AVLNode:
    """Node for AVL tree storing Product objects"""
    def __init__(self, product):
        self.product = product
        self.key = product.product_id # Sorting key
        self.left: Optional['AVLNode'] = None
        self.right: Optional['AVLNode'] = None
        self.height = 1 # Node height for balance calculation


class ProductTree:
    """AVL tree for efficient product management by product_id"""
    def __init__(self):
        self.root: Optional[AVLNode] = None
        self._size = 0
        self._name_index = {} # Hash map for quick name search
        self._category_index = {} # Hash map for quick category search

    # ========== CRUD Operations ==========
    
    def insert(self, product) -> bool:
        """Insert new product, returns False if product_id already exists"""
        if self.search(product.product_id) is not None:
            return False
        
        self.root = self._insert(self.root, product)
        self._size += 1
        self._update_indexes(product, 'add')
        return True

    def search(self, product_id: int):
        """Find product by ID, returns None if not found"""
        node = self._search(self.root, product_id)
        return node.product if node else None

    def update(self, product_id: int, **kwargs) -> bool:
        """Update product fields, handles ID changes automatically"""
        product = self.search(product_id)
        if product is None:
            return False
        
        # Store old values for index updates
        old_name = product.full_name()
        old_category = getattr(product, 'category', None)
        old_id = product.product_id
        
        # Update all provided fields
        for key, value in kwargs.items():
            if hasattr(product, key):
                setattr(product, key, value)
        
        # Update indexes with new values
        self._update_indexes(product, 'update', old_name=old_name, old_category=old_category)
        
        # If ID changed, remove old node and insert new one
        if 'product_id' in kwargs:
            new_id = kwargs['product_id']
            if old_id != new_id:
                self.delete(old_id)
                return self.insert(product)
        
        return True

    def delete(self, product_id: int) -> bool:
        """Remove product by ID, returns False if not found"""
        product = self.search(product_id)
        if product is None:
            return False
        
        self.root = self._delete(self.root, product_id)
        self._size -= 1
        self._update_indexes(product, 'remove')
        return True

    # ========== Query Operations ==========
    
    def get_all(self) -> List:
        """Get all products sorted by ID (in-order traversal)"""
        result = []
        self._inorder(self.root, result)
        return result

    def get_by_name(self, name: str) -> List:
        """Find products containing name (case-insensitive)"""
        name = name.lower()
        return self._name_index.get(name, [])

    def get_by_category(self, category: str) -> List:
        """Find all products in specific category"""
        return self._category_index.get(category, [])

    def range_search(self, min_id: int, max_id: int) -> List:
        """Find products with IDs in range [min_id, max_id]"""
        result = []
        self._range_search(self.root, min_id, max_id, result)
        return result

    def count(self) -> int:
        """Get total number of products"""
        return self._size

    def is_empty(self) -> bool:
        """Check if tree contains no products"""
        return self.root is None

    # ========== AVL Tree Internal Operations ==========
    
    def _height(self, node: Optional[AVLNode]) -> int:
        """Get node height, returns 0 for None"""
        return node.height if node else 0

    def _balance_factor(self, node: AVLNode) -> int:
        """Calculate balance factor: height(left) - height(right)"""
        return self._height(node.left) - self._height(node.right)

    def _update_height(self, node: AVLNode):
        """Update node height based on children"""
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _rotate_right(self, y: AVLNode) -> AVLNode:
        """Right rotation for left-left imbalance case"""
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x: AVLNode) -> AVLNode:
        """Left rotation for right-right imbalance case"""
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        self._update_height(x)
        self._update_height(y)
        return y

    def _balance(self, node: AVLNode, key: int) -> AVLNode:
        """Balance node after insert/delete, returns new root of subtree"""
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

    def _insert(self, node: Optional[AVLNode], product) -> AVLNode:
        """Recursive insert helper"""
        if node is None:
            return AVLNode(product)

        if product.product_id < node.key:
            node.left = self._insert(node.left, product)
        elif product.product_id > node.key:
            node.right = self._insert(node.right, product)
        else:
            return node # Duplicate key

        return self._balance(node, product.product_id)

    def _search(self, node: Optional[AVLNode], key: int) -> Optional[AVLNode]:
        """Recursive search helper"""
        if node is None or node.key == key:
            return node

        if key < node.key:
            return self._search(node.left, key)
        return self._search(node.right, key)

    def _min_value_node(self, node: AVLNode) -> AVLNode:
        """Find node with minimum key in subtree"""
        current = node
        while current.left:
            current = current.left
        return current

    def _delete(self, node: Optional[AVLNode], key: int) -> Optional[AVLNode]:
        """Recursive delete helper"""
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

    def _inorder(self, node: Optional[AVLNode], result: List):
        """In-order traversal for sorted output"""
        if node:
            self._inorder(node.left, result)
            result.append(node.product)
            self._inorder(node.right, result)

    def _range_search(self, node: Optional[AVLNode], min_id: int, max_id: int, result: List):
        """Range search using BST property"""
        if node is None:
            return

        if min_id < node.key:
            self._range_search(node.left, min_id, max_id, result)

        if min_id <= node.key <= max_id:
            result.append(node.product)

        if max_id > node.key:
            self._range_search(node.right, min_id, max_id, result)

    # ========== Index Management ==========
    
    def _update_indexes(self, product, operation: str, old_name=None, old_category=None):
        """Maintain name and category indexes for fast lookups"""
        name = product.full_name().lower()
        category = getattr(product, 'category', 'general')
        
        if operation == 'add':
            # Add to name index
            if name not in self._name_index:
                self._name_index[name] = []
            self._name_index[name].append(product)
            
            # Add to category index
            if category not in self._category_index:
                self._category_index[category] = []
            self._category_index[category].append(product)
            
        elif operation == 'remove':
            # Remove from name index
            if name in self._name_index:
                self._name_index[name] = [p for p in self._name_index[name] if p.product_id != product.product_id]
                if not self._name_index[name]:
                    del self._name_index[name]
            
            # Remove from category index
            if category in self._category_index:
                self._category_index[category] = [p for p in self._category_index[category] if p.product_id != product.product_id]
                if not self._category_index[category]:
                    del self._category_index[category]
                    
        elif operation == 'update':
            # Update name index if name changed
            if old_name and old_name.lower() != name:
                if old_name.lower() in self._name_index:
                    self._name_index[old_name.lower()] = [p for p in self._name_index[old_name.lower()] if p.product_id != product.product_id]
                    if not self._name_index[old_name.lower()]:
                        del self._name_index[old_name.lower()]
                
                if name not in self._name_index:
                    self._name_index[name] = []
                self._name_index[name].append(product)
            
            # Update category index if category changed
            if old_category and old_category != category:
                if old_category in self._category_index:
                    self._category_index[old_category] = [p for p in self._category_index[old_category] if p.product_id != product.product_id]
                    if not self._category_index[old_category]:
                        del self._category_index[old_category]
                
                if category not in self._category_index:
                    self._category_index[category] = []
                self._category_index[category].append(product)

    # ========== File Operations ==========
    
    def save(self, filename: str = "storage/products.json"):
        """Save all products to JSON file"""
        products = self.get_all()
        data = [p.to_dict() for p in products]

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, filename: str = "storage/products.json"):
        """Load products from JSON file, clears existing data"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.root = None
            self._size = 0
            self._name_index.clear()
            self._category_index.clear()

            for item in data:
                from models.product import Product
                product = Product.from_dict(item)
                self.insert(product)

        except FileNotFoundError:
            pass # File doesn't exist yet
        except json.JSONDecodeError:
            pass # Corrupted file, skip loading

    # ========== Utility Methods ==========
    
    def get_stats(self) -> dict:
        """Get tree statistics for monitoring"""
        return {
            'total_products': self._size,
            'tree_height': self._height(self.root),
            'name_index_size': len(self._name_index),
            'category_index_size': len(self._category_index)
        }

    def clear(self):
        """Remove all products from tree"""
        self.root = None
        self._size = 0
        self._name_index.clear()
        self._category_index.clear()

    def exists(self, product_id: int) -> bool:
        """Check if product exists without retrieving it"""
        return self.search(product_id) is not None
