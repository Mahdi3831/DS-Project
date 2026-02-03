import time
from typing import List, Optional, Callable
from datetime import datetime
import os


class SortEngine:
    """Sorting engine with manual algorithms and unified logging"""
    
    def __init__(self, logger: Optional[object] = None):
        self.logger = logger
        self.comparison_count = 0
        self.swap_count = 0
        self._validation_errors = []
    
    # ========== VALIDATION METHODS ==========
    
    def _validate_sort_input(self, products: List, criteria: str, ascending: bool) -> bool:
        """Validate sort input parameters"""
        self._validation_errors.clear()
        
        if not isinstance(products, list):
            self._validation_errors.append("Products must be a list")
            return False
        
        if not products:
            self._validation_errors.append("Product list is empty")
            return False
        
        valid_criteria = ["price", "ram", "storage"]
        if criteria not in valid_criteria:
            self._validation_errors.append(f"Invalid criteria. Must be one of: {', '.join(valid_criteria)}")
            return False
        
        if not isinstance(ascending, bool):
            self._validation_errors.append("Ascending must be boolean")
            return False
        
        # Check each product has required attributes
        for i, product in enumerate(products):
            if not hasattr(product, criteria):
                self._validation_errors.append(f"Product at index {i} missing '{criteria}' attribute")
                return False
        
        return True
    
    def _validate_product_list(self, products: List) -> bool:
        """Validate product list for sorting"""
        if not products:
            return False
        
        for product in products:
            if not hasattr(product, 'product_id'):
                return False
        
        return True
    
    # ========== LOGGING METHODS ==========
    
    def _log_operation(self, operation: str, criteria: str = "", 
                      item_count: int = 0, sort_time: float = 0.0,
                      level: str = "info", error_msg: str = ""):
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
            direction = "ascending" if "ascending" in operation.lower() else "descending"
            
            log_line = f"[{timestamp}] [SORT] {prefix}: {operation}"
            
            if criteria:
                log_line += f" | Criteria: {criteria}"
            
            if item_count > 0:
                log_line += f" | Items: {item_count}"
            
            if "sort" in operation.lower():
                log_line += f" | Direction: {direction}"
            
            if sort_time > 0:
                log_line += f" | Time: {sort_time:.2f}ms"
            
            if self.comparison_count > 0:
                log_line += f" | Comparisons: {self.comparison_count}"
            
            if self.swap_count > 0:
                log_line += f" | Swaps: {self.swap_count}"
            
            if error_msg:
                log_line += f" | Error: {error_msg}"
            
            # Save to activity.log
            logs_dir = "logs"
            os.makedirs(logs_dir, exist_ok=True)
            
            log_file = os.path.join(logs_dir, "activity.log")
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')
            
            # Print to console with colors
            if level == "success":
                print(f"\033[92m[SORT] Success: {operation}\033[0m")
                if criteria:
                    print(f" Criteria: {criteria}")
                if item_count > 0:
                    print(f" Items: {item_count} | Time: {sort_time:.2f}ms")
            elif level == "error":
                print(f"\033[91m[SORT] Error: {operation}\033[0m")
                if error_msg:
                    print(f" {error_msg}")
            elif level == "warning":
                print(f"\033[93m[SORT] Warning: {operation}\033[0m")
                if error_msg:
                    print(f" {error_msg}")
            else:
                print(f"\033[94m[SORT] Info: {operation}\033[0m")
                if criteria:
                    print(f" Criteria: {criteria}")
            
        except Exception as e:
            print(f"\033[91mSort logging error: {e}\033[0m")
    
    # ========== COMPARISON FUNCTIONS ==========
    
    def _get_comparison_func(self, criteria: str, ascending: bool = True) -> Callable:
        """Get comparison function for specific criteria"""
        
        def compare_price(a, b):
            self.comparison_count += 1
            if ascending:
                return a.price <= b.price
            else:
                return a.price >= b.price
        
        def compare_ram(a, b):
            self.comparison_count += 1
            if ascending:
                return a.ram <= b.ram
            else:
                return a.ram >= b.ram
        
        def compare_storage(a, b):
            self.comparison_count += 1
            if ascending:
                return a.storage <= b.storage
            else:
                return a.storage >= b.storage
        
        # Map criteria to comparison functions
        comparison_map = {
            "price": compare_price,
            "ram": compare_ram,
            "storage": compare_storage
        }
        
        return comparison_map.get(criteria, compare_price)
    
    # ========== MERGE SORT IMPLEMENTATION ==========
    
    def merge_sort(self, products: List, criteria: str = "price", ascending: bool = True) -> List:
        """
        Manual implementation of Merge Sort
        Stable algorithm with O(n log n) time complexity
        """
        start_time = time.time()
        self.comparison_count = 0
        self.swap_count = 0
        
        try:
            # Input validation
            if not self._validate_sort_input(products, criteria, ascending):
                error_msg = " | ".join(self._validation_errors)
                sort_time = (time.time() - start_time) * 1000
                self._log_operation("MERGE_SORT", criteria, len(products), 
                                   sort_time, "error", error_msg)
                return []
            
            if len(products) <= 1:
                sort_time = (time.time() - start_time) * 1000
                self._log_operation("MERGE_SORT", criteria, len(products), 
                                   sort_time, "info", "List already sorted")
                return products.copy()
            
            # Get comparison function
            compare_func = self._get_comparison_func(criteria, ascending)
            
            # Recursive merge sort
            sorted_products = self._merge_sort_recursive(products, compare_func)
            
            sort_time = (time.time() - start_time) * 1000
            
            if sorted_products and len(sorted_products) == len(products):
                direction = "ascending" if ascending else "descending"
                self._log_operation("MERGE_SORT", criteria, len(products), 
                                   sort_time, "success", 
                                   f"Sorted {len(products)} items ({direction})")
            else:
                self._log_operation("MERGE_SORT", criteria, len(products), 
                                   sort_time, "warning", 
                                   "Sort completed but result may be incomplete")
            
            return sorted_products
            
        except Exception as e:
            sort_time = (time.time() - start_time) * 1000
            self._log_operation("MERGE_SORT", criteria, len(products), 
                               sort_time, "error", f"Exception: {str(e)}")
            return products.copy()
    
    def _merge_sort_recursive(self, products: List, compare_func: Callable) -> List:
        """Recursive part of merge sort"""
        if len(products) <= 1:
            return products.copy()
        
        mid = len(products) // 2
        left = products[:mid]
        right = products[mid:]
        
        left_sorted = self._merge_sort_recursive(left, compare_func)
        right_sorted = self._merge_sort_recursive(right, compare_func)
        
        return self._merge_sorted_lists(left_sorted, right_sorted, compare_func)
    
    def _merge_sorted_lists(self, left: List, right: List, compare_func: Callable) -> List:
        """Merge two sorted lists"""
        result = []
        i = j = 0
        
        while i < len(left) and j < len(right):
            if compare_func(left[i], right[j]):
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
            self.swap_count += 1
        
        result.extend(left[i:])
        result.extend(right[j:])
        
        return result
    
    # ========== QUICK SORT IMPLEMENTATION ==========
    
    def quick_sort(self, products: List, criteria: str = "price", ascending: bool = True) -> List:
        """
        Manual implementation of Quick Sort
        In-place sorting with O(n log n) average time
        """
        start_time = time.time()
        self.comparison_count = 0
        self.swap_count = 0
        
        try:
            # Input validation
            if not self._validate_sort_input(products, criteria, ascending):
                error_msg = " | ".join(self._validation_errors)
                sort_time = (time.time() - start_time) * 1000
                self._log_operation("QUICK_SORT", criteria, len(products), 
                                   sort_time, "error", error_msg)
                return []
            
            if len(products) <= 1:
                sort_time = (time.time() - start_time) * 1000
                self._log_operation("QUICK_SORT", criteria, len(products), 
                                   sort_time, "info", "List already sorted")
                return products.copy()
            
            # Get comparison function
            compare_func = self._get_comparison_func(criteria, ascending)
            
            # Recursive quick sort (make a copy to avoid modifying original)
            sorted_products = products.copy()
            self._quick_sort_recursive(sorted_products, 0, len(sorted_products)-1, compare_func)
            
            sort_time = (time.time() - start_time) * 1000
            
            if sorted_products and len(sorted_products) == len(products):
                direction = "ascending" if ascending else "descending"
                self._log_operation("QUICK_SORT", criteria, len(products), 
                                   sort_time, "success", 
                                   f"Sorted {len(products)} items ({direction})")
            else:
                self._log_operation("QUICK_SORT", criteria, len(products), 
                                   sort_time, "warning", 
                                   "Sort completed but result may be incomplete")
            
            return sorted_products
            
        except Exception as e:
            sort_time = (time.time() - start_time) * 1000
            self._log_operation("QUICK_SORT", criteria, len(products), 
                               sort_time, "error", f"Exception: {str(e)}")
            return products.copy()
    
    def _quick_sort_recursive(self, products: List, low: int, high: int, compare_func: Callable):
        """Recursive part of quick sort"""
        if low < high:
            pi = self._partition(products, low, high, compare_func)
            self._quick_sort_recursive(products, low, pi-1, compare_func)
            self._quick_sort_recursive(products, pi+1, high, compare_func)
    
    def _partition(self, products: List, low: int, high: int, compare_func: Callable) -> int:
        """Partition step for quick sort"""
        pivot = products[high]
        i = low - 1
        
        for j in range(low, high):
            if compare_func(products[j], pivot):
                i += 1
                products[i], products[j] = products[j], products[i]
                self.swap_count += 1
            self.comparison_count += 1
        
        products[i+1], products[high] = products[high], products[i+1]
        self.swap_count += 1
        return i + 1
    
    # ========== SIMPLE SORTING METHODS ==========
    
    def sort_by_price(self, products: List, ascending: bool = True) -> List:
        """Sort products by price using merge sort"""
        return self.merge_sort(products, "price", ascending)
    
    def sort_by_ram(self, products: List, ascending: bool = True) -> List:
        """Sort products by RAM using quick sort"""
        return self.quick_sort(products, "ram", ascending)
    
    def sort_by_storage(self, products: List, ascending: bool = True) -> List:
        """Sort products by storage using quick sort"""
        return self.quick_sort(products, "storage", ascending)
    
    # ========== UTILITY METHODS ==========
    
    def display_sorted_results(self, products: List, criteria: str, 
                              ascending: bool = True, limit: int = 10):
        """Display sorted products in a readable format"""
        if not products:
            self._log_operation("DISPLAY_RESULTS", criteria, 0, 0, "warning", 
                              "No products to display")
            return
        
        if not self._validate_product_list(products):
            self._log_operation("DISPLAY_RESULTS", criteria, len(products), 0, "error",
                              "Invalid product list")
            return
        
        direction = "ascending" if ascending else "descending"
        
        self._log_operation("DISPLAY_RESULTS", criteria, len(products), 0, "info",
                          f"Showing {min(limit, len(products))} of {len(products)} items")
        
        print(f"\n\033[94mSorted by {criteria} ({direction}):\033[0m")
        print("=" * 70)
        
        for i, product in enumerate(products[:limit], 1):
            if criteria == "price":
                value = f"{getattr(product, 'price', 0):,} Toman"
            elif criteria == "ram":
                value = f"{getattr(product, 'ram', 0)}GB"
            elif criteria == "storage":
                value = f"{getattr(product, 'storage', 0)}GB"
            
            print(f"{i:2}. {getattr(product, 'full_name', lambda: 'Unknown')():30} | {criteria}: {value:15}")
        
        if len(products) > limit:
            print(f"\033[90m... and {len(products) - limit} more products\033[0m")
    
    def compare_algorithms(self, products: List, criteria: str = "price", 
                          ascending: bool = True) -> dict:
        """Compare performance of different sorting algorithms"""
        if not self._validate_sort_input(products, criteria, ascending):
            error_msg = " | ".join(self._validation_errors)
            self._log_operation("ALGORITHM_COMPARISON", criteria, len(products), 
                               0, "error", error_msg)
            return {}
        
        results = {}
        
        # Test Merge Sort
        self.comparison_count = 0
        self.swap_count = 0
        start_time = time.time()
        merge_result = self.merge_sort(products.copy(), criteria, ascending)
        merge_time = (time.time() - start_time) * 1000
        merge_comparisons = self.comparison_count
        merge_swaps = self.swap_count
        
        # Test Quick Sort
        self.comparison_count = 0
        self.swap_count = 0
        start_time = time.time()
        quick_result = self.quick_sort(products.copy(), criteria, ascending)
        quick_time = (time.time() - start_time) * 1000
        quick_comparisons = self.comparison_count
        quick_swaps = self.swap_count
        
        # Verify both produce same order (for valid comparison)
        is_same = len(merge_result) == len(quick_result)
        if is_same:
            for a, b in zip(merge_result, quick_result):
                if getattr(a, 'product_id', None) != getattr(b, 'product_id', None):
                    is_same = False
                    break
        
        results = {
            "merge_sort": {
                "time_ms": merge_time,
                "comparisons": merge_comparisons,
                "swaps": merge_swaps,
                "sorted": len(merge_result) == len(products)
            },
            "quick_sort": {
                "time_ms": quick_time,
                "comparisons": quick_comparisons,
                "swaps": quick_swaps,
                "sorted": len(quick_result) == len(products)
            },
            "same_result": is_same,
            "product_count": len(products),
            "criteria": criteria,
            "ascending": ascending
        }
        
        # Log comparison results
        self._log_operation("ALGORITHM_COMPARISON", criteria, len(products), 
                           max(merge_time, quick_time), "info",
                           f"Comparison completed - Same result: {is_same}")
        
        # Display comparison
        print(f"\n\033[95mAlgorithm Comparison for {criteria}:\033[0m")
        print("=" * 70)
        print(f"{'Algorithm':12} {'Time (ms)':12} {'Comparisons':12} {'Swaps':12}")
        print("-" * 70)
        print(f"{'Merge Sort':12} {merge_time:12.2f} {merge_comparisons:12} {merge_swaps:12}")
        print(f"{'Quick Sort':12} {quick_time:12.2f} {quick_comparisons:12} {quick_swaps:12}")
        print("-" * 70)
        
        if merge_time < quick_time:
            print(f"\033[92mMerge Sort is {quick_time/merge_time:.1f}x faster\033[0m")
        else:
            print(f"\033[92mQuick Sort is {merge_time/quick_time:.1f}x faster\033[0m")
        
        return results
    
    def get_statistics(self) -> dict:
        """Get current sorting statistics"""
        return {
            "comparison_count": self.comparison_count,
            "swap_count": self.swap_count,
            "validation_errors": self._validation_errors.copy()
        }
    
    def reset_statistics(self):
        """Reset sorting statistics"""
        self.comparison_count = 0
        self.swap_count = 0
        self._validation_errors.clear()
