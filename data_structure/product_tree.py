from typing import Optional, List, Dict, Any
import json
import os
from datetime import datetime


class AVLNode:
    """Node for AVL tree storing Product objects"""
    def __init__(self, product):
        self.product = product
        self.key = product.product_id
        self.left: Optional['AVLNode'] = None
        self.right: Optional['AVLNode'] = None
        self.height = 1


class ProductTree:
    """AVL tree for efficient product management by product_id"""
    
    def __init__(self, logger: Optional[Any] = None, search_engine: Optional[Any] = None):
        self.root: Optional[AVLNode] = None
        self._size = 0
        self._name_index = {}
        self.logger = logger
        self._validation_errors = []
        self.search_engine = search_engine

    # ========== CACHE INVALIDATION ==========
    
    def _invalidate_search_cache(self):
        """Invalidate search engine cache when products change"""
        if self.search_engine:
            try:
                self.search_engine.invalidate_cache()
                self._log_operation("CACHE_INVALIDATE", None, 
                                  "Search cache invalidated due to product changes", 
                                  "info")
            except Exception as e:
                self._log_operation("CACHE_ERROR", None, 
                                  f"Failed to invalidate search cache: {str(e)}", 
                                  "error")
        else:
            self._log_operation("CACHE_WARNING", None, 
                              "Search engine not connected, cache may be stale", 
                              "warning")
    
    # ========== VALIDATION METHODS ==========
    
    def _validate_product_id(self, product_id: int) -> bool:
        if not isinstance(product_id, int):
            self._validation_errors.append("Error: Product ID must be an integer")
            return False
        if product_id <= 0:
            self._validation_errors.append("Error: Product ID must be positive")
            return False
        return True
    
    def _validate_product(self, product) -> bool:
        if not hasattr(product, 'product_id'):
            self._validation_errors.append("Error: Product must have product_id attribute")
            return False
        
        required_attrs = ['brand', 'model', 'price', 'ram', 'storage']
        for attr in required_attrs:
            if not hasattr(product, attr):
                self._validation_errors.append(f"Error: Product missing required attribute: {attr}")
                return False
        
        if not isinstance(product.price, (int, float)) or product.price < 0:
            self._validation_errors.append(f"Error: Invalid price: {product.price}")
            return False
        
        if not isinstance(product.ram, int) or product.ram <= 0:
            self._validation_errors.append(f"Error: Invalid RAM: {product.ram}")
            return False
        
        if not isinstance(product.storage, int) or product.storage <= 0:
            self._validation_errors.append(f"Error: Invalid storage: {product.storage}")
            return False
        
        return self._validate_product_id(product.product_id)
    
    # ========== LOGGING METHODS ==========
    
    def _log_operation(self, operation: str, product_id: Optional[int] = None, 
                      message: str = "", level: str = "info", **kwargs):
        """Log operation with unified format"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Level prefixes
            level_prefixes = {
                "success": "Success",
                "error": "Error",
                "warning": "Warning", 
                "info": "Info"
            }
            
            prefix = level_prefixes.get(level, "Info")
            
            log_line = f"[{timestamp}] [PRODUCT_TREE] {prefix}: {operation}"
            
            if product_id:
                log_line += f" | ID: {product_id}"
            
            if message:
                log_line += f" | {message}"
            
            # Print to console with colors
            if level == "success":
                print(f"\033[92m[PRODUCT_TREE] Success: {operation}\033[0m")
                if message:
                    print(f" {message}")
            elif level == "error":
                print(f"\033[91m[PRODUCT_TREE] Error: {operation}\033[0m")
                if message:
                    print(f" {message}")
            elif level == "warning":
                print(f"\033[93m[PRODUCT_TREE] Warning: {operation}\033[0m")
                if message:
                    print(f" {message}")
            else:
                print(f"\033[94m[PRODUCT_TREE] Info: {operation}\033[0m")
                if message:
                    print(f" {message}")
            
            # Save to activity.log
            self._save_log_to_file(timestamp, operation, product_id, message, level)
            
        except Exception as e:
            print(f"\033[91mProductTree logging error: {e}\033[0m")
    
    def _save_log_to_file(self, timestamp: str, operation: str, product_id: Optional[int], 
                         message: str, level: str):
        """Save log entry to activity.log file"""
        try:
            logs_dir = "ds/project/logs"
            os.makedirs(logs_dir, exist_ok=True)
            
            log_file = os.path.join(logs_dir, "activity.log")
            
            level_prefixes = {
                "success": "Success",
                "error": "Error",
                "warning": "Warning", 
                "info": "Info"
            }
            
            prefix = level_prefixes.get(level, "Info")
            
            log_line = f"[{timestamp}] [PRODUCT_TREE] {prefix}: {operation}"
            
            if product_id:
                log_line += f" | ID: {product_id}"
            
            if message:
                log_line += f" | {message}"
            
            # Append to activity.log
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')
                
        except Exception as e:
            print(f"\033[91mError saving log to file: {e}\033[0m")
    
    # ========== CRUD OPERATIONS ==========
    
    def insert(self, product) -> bool:
        try:
            if not self._validate_product(product):
                error_msg = " | ".join(self._validation_errors)
                self._log_operation("INSERT", product.product_id, 
                                  f"Validation failed: {error_msg}", 
                                  "error")
                return False
            
            if self._search_by_id(self.root, product.product_id) is not None:
                self._log_operation("INSERT", product.product_id, 
                                  "Product ID already exists", "error")
                return False
            
            self.root = self._insert_node(self.root, product)
            self._size += 1
            self._update_name_index(product, 'add')
            
            self._log_operation("INSERT", product.product_id, 
                              f"Added product: {product.full_name()}", "success")
            
            self._invalidate_search_cache()
            
            return True
            
        except Exception as e:
            self._log_operation("INSERT", getattr(product, 'product_id', None), 
                              f"Exception: {str(e)}", "error")
            return False
    
    def search(self, product_id: int, log_operation: bool = True):
        try:
            if not self._validate_product_id(product_id):
                error_msg = " | ".join(self._validation_errors)
                self._log_operation("SEARCH", product_id, 
                                  f"Validation failed: {error_msg}", 
                                  "error")
                return None
            
            node = self._search_by_id(self.root, product_id)
            
            if node:
                if log_operation:
                    self._log_operation("SEARCH", product_id, 
                                      f"Found product: {node.product.full_name()}", "success")
                return node.product
            else:
                if log_operation:
                    self._log_operation("SEARCH", product_id, 
                                      "Product not found", "warning")
                return None
                
        except Exception as e:
            if log_operation:
                self._log_operation("SEARCH", product_id, 
                                  f"Exception: {str(e)}", "error")
            return None
    
    def update(self, product_id: int, **kwargs) -> bool:
        try:
            if not self._validate_product_id(product_id):
                error_msg = " | ".join(self._validation_errors)
                self._log_operation("UPDATE", product_id, 
                                  f"Validation failed: {error_msg}", 
                                  "error")
                return False
            
            product = self.search(product_id)
            if product is None:
                return False
            
            valid_fields = ['brand', 'model', 'color', 'weight', 'processor', 
                           'camera', 'ram', 'storage', 'battery', 'price', 
                           'rating', 'sold_count']
            
            invalid_fields = []
            for key in kwargs:
                if key not in valid_fields and key != 'product_id':
                    invalid_fields.append(key)
            
            if invalid_fields:
                self._log_operation("UPDATE", product_id, 
                                  f"Invalid fields: {', '.join(invalid_fields)}", 
                                  "error")
                return False
            
            old_name = product.full_name()
            old_id = product.product_id
            
            changes = []
            for key, value in kwargs.items():
                if hasattr(product, key):
                    old_value = getattr(product, key)
                    setattr(product, key, value)
                    changes.append(f"{key}: {old_value} → {value}")
            
            self._update_name_index(product, 'update', old_name=old_name)
            
            if 'product_id' in kwargs:
                new_id = kwargs['product_id']
                if old_id != new_id:
                    self.delete(old_id)
                    return self.insert(product)
            
            if changes:
                self._log_operation("UPDATE", product_id, 
                                  f"Updated: {', '.join(changes)}", "success")
            else:
                self._log_operation("UPDATE", product_id, 
                                  "No changes made", "info")
            
            self._invalidate_search_cache()
            
            return True
            
        except Exception as e:
            self._log_operation("UPDATE", product_id, 
                              f"Exception: {str(e)}", "error")
            return False
    
    def delete(self, product_id: int) -> bool:
        try:
            if not self._validate_product_id(product_id):
                error_msg = " | ".join(self._validation_errors)
                self._log_operation("DELETE", product_id, 
                                  f"Validation failed: {error_msg}", 
                                  "error")
                return False
            
            product = self.search(product_id, log_operation=False)
            if product is None:
                self._log_operation("DELETE", product_id, 
                                  "Product not found", "error")
                return False
            
            self.root = self._delete_node(self.root, product_id)
            self._size -= 1
            self._update_name_index(product, 'remove')
            
            self._log_operation("DELETE", product_id, 
                              f"Deleted product: {product.full_name()}", "success")
            
            self._invalidate_search_cache()

            return True
            
        except Exception as e:
            self._log_operation("DELETE", product_id, 
                              f"Exception: {str(e)}", "error")
            return False
    
    # ========== FILE OPERATIONS ==========
    
    def save(self, filename: str = "ds/project/storage/products.json") -> bool:
        try:
            if not filename.endswith('.json'):
                filename += '.json'
            
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            products = self.get_all()
            data = []
            
            for product in products:
                try:
                    data.append(product.to_dict())
                except Exception as e:
                    print(f"\033[91mError serializing product {product.product_id}: {e}\033[0m")
                    continue
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self._log_operation("SAVE", None, 
                              f"Saved {len(data)} products to {filename}", "success")
            return True
            
        except PermissionError:
            self._log_operation("SAVE", None, 
                              f"Permission denied: {filename}", "error")
            return False
        except Exception as e:
            self._log_operation("SAVE", None, 
                              f"Error saving to {filename}: {str(e)}", "error")
            return False
    
    def load(self, filename: str = "ds/project/storage/products.json") -> bool:
        try:
            if not os.path.exists(filename):
                self._log_operation("LOAD", None, 
                                  f"File not found: {filename}", "error")
                return False
            
            file_size = os.path.getsize(filename)
            if file_size > 10 * 1024 * 1024:
                self._log_operation("LOAD", None, 
                                  f"File too large: {file_size} bytes", "error")
                return False
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.root = None
            self._size = 0
            self._name_index.clear()
            
            from models.product import Product
            
            loaded_count = 0
            error_count = 0
            
            for item in data:
                try:
                    required_fields = ['product_id', 'brand', 'model', 'price']
                    for field in required_fields:
                        if field not in item:
                            error_count += 1
                            continue
                    
                    product = Product.from_dict(item)
                    if self.insert(product):
                        loaded_count += 1
                    else:
                        error_count += 1
                        
                except Exception:
                    error_count += 1
                    continue
            
            if loaded_count > 0:
                self._log_operation("LOAD", None, 
                                  f"Loaded {loaded_count} products ({error_count} errors)", 
                                  "success")
            else:
                self._log_operation("LOAD", None, 
                                  f"Failed to load any products ({error_count} errors)", 
                                  "error")
            
            return loaded_count > 0
            
        except json.JSONDecodeError as e:
            self._log_operation("LOAD", None, 
                              f"Invalid JSON: {str(e)}", "error")
            return False
        except Exception as e:
            self._log_operation("LOAD", None, 
                              f"Error loading: {str(e)}", "error")
            return False
    
    # ========== AVL TREE CORE ==========
    
    def _height(self, node: Optional[AVLNode]) -> int:
        return node.height if node else 0
    
    def _balance_factor(self, node: AVLNode) -> int:
        return self._height(node.left) - self._height(node.right)
    
    def _update_height(self, node: AVLNode):
        node.height = 1 + max(self._height(node.left), self._height(node.right))
    
    def _rotate_right(self, y: AVLNode) -> AVLNode:
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        self._update_height(y)
        self._update_height(x)
        return x
    
    def _rotate_left(self, x: AVLNode) -> AVLNode:
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        self._update_height(x)
        self._update_height(y)
        return y
    
    def _balance(self, node: AVLNode, key: int) -> AVLNode:
        self._update_height(node)
        balance = self._balance_factor(node)
        
        if balance > 1 and key < node.left.key:
            return self._rotate_right(node)
        
        if balance < -1 and key > node.right.key:
            return self._rotate_left(node)
        
        if balance > 1 and key > node.left.key:
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        
        if balance < -1 and key < node.right.key:
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        
        return node
    
    def _insert_node(self, node: Optional[AVLNode], product) -> AVLNode:
        if node is None:
            return AVLNode(product)
        
        if product.product_id < node.key:
            node.left = self._insert_node(node.left, product)
        elif product.product_id > node.key:
            node.right = self._insert_node(node.right, product)
        else:
            return node
        
        return self._balance(node, product.product_id)
    
    def _search_by_id(self, node: Optional[AVLNode], key: int) -> Optional[AVLNode]:
        if node is None or node.key == key:
            return node
        
        if key < node.key:
            return self._search_by_id(node.left, key)
        return self._search_by_id(node.right, key)
    
    def _min_value_node(self, node: AVLNode) -> AVLNode:
        current = node
        while current.left:
            current = current.left
        return current
    
    def _delete_node(self, node: Optional[AVLNode], key: int) -> Optional[AVLNode]:
        if node is None:
            return None
        
        if key < node.key:
            node.left = self._delete_node(node.left, key)
        elif key > node.key:
            node.right = self._delete_node(node.right, key)
        else:
            if node.left is None:
                return node.right
            elif node.right is None:
                return node.left
            
            temp = self._min_value_node(node.right)
            node.key = temp.key
            node.product = temp.product
            node.right = self._delete_node(node.right, temp.key)
        
        if node is None:
            return node
        
        return self._balance(node, key)
    
    def _inorder(self, node: Optional[AVLNode], result: List):
        if node:
            self._inorder(node.left, result)
            result.append(node.product)
            self._inorder(node.right, result)
    
    # ========== NAME INDEX ==========
    
    def _update_name_index(self, product, operation: str, old_name: Optional[str] = None):
        name = product.full_name().lower()
        
        if operation == 'add':
            if name not in self._name_index:
                self._name_index[name] = []
            self._name_index[name].append(product)
        
        elif operation == 'remove':
            if name in self._name_index:
                self._name_index[name] = [
                    p for p in self._name_index[name] 
                    if p.product_id != product.product_id
                ]
                if not self._name_index[name]:
                    del self._name_index[name]
        
        elif operation == 'update' and old_name:
            old_name_lower = old_name.lower()
            if old_name_lower != name:
                if old_name_lower in self._name_index:
                    self._name_index[old_name_lower] = [
                        p for p in self._name_index[old_name_lower]
                        if p.product_id != product.product_id
                    ]
                    if not self._name_index[old_name_lower]:
                        del self._name_index[old_name_lower]
                
                if name not in self._name_index:
                    self._name_index[name] = []
                self._name_index[name].append(product)
    
    # ========== PUBLIC METHODS ==========
    
    def get_all(self) -> List:
        result = []
        self._inorder(self.root, result)
        return result
    
    def get_by_name(self, name: str) -> List:
        name_lower = name.strip().lower()
        if not name_lower:
            return []
        
        if name_lower in self._name_index:
            return self._name_index[name_lower].copy()
        
        results = []
        for index_name, products in self._name_index.items():
            if name_lower in index_name:
                results.extend(products)
        
        return results
    
    def count(self) -> int:
        return self._size
    
    def is_empty(self) -> bool:
        return self.root is None
    
    def exists(self, product_id: int) -> bool:
        try:
            if not isinstance(product_id, int) or product_id <= 0:
                return False
        
            node = self._search_by_id(self.root, product_id)
            return node is not None
        except Exception:
            return False

    
    def clear(self):
        old_size = self._size
        self.root = None
        self._size = 0
        self._name_index.clear()
        self._log_operation("CLEAR", None, 
                          f"Cleared {old_size} products", "success")
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            'total_products': self._size,
            'tree_height': self._height(self.root),
            'unique_names': len(self._name_index),
            'is_empty': self.is_empty()
        }
