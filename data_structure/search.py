from typing import List, Optional
import time
import os
from datetime import datetime


class SearchEngine:
    def __init__(self, product_tree, logger: Optional[object] = None):
        self.product_tree = product_tree
        self.logger = logger
        self._price_cache = None
        self._cache_timestamp = None
        self._cache_valid = False
    
    # ========== CACHE MANAGEMENT ==========
    
    def _get_cached_sorted_products(self) -> Optional[List]:
        """Get sorted products from cache or create new cache"""
        if self._cache_valid and self._price_cache is not None:
            if self._cache_timestamp and (time.time() - self._cache_timestamp < 30):
                return self._price_cache
        
        try:
            all_products = self.product_tree.get_all()
            if not all_products:
                return None
            
            self._price_cache = self._merge_sort_by_price(all_products)
            self._cache_timestamp = time.time()
            self._cache_valid = True
            
            self._log_search_operation("CACHE", 
                                     f"Created cache for {len(all_products)} products", 
                                     len(all_products), 0, "success")
            
            return self._price_cache
            
        except Exception as e:
            self._log_search_operation("ERROR", 
                                     f"Cache creation failed: {str(e)}",
                                     0, 0, "error")
            return None
    
    def invalidate_cache(self):
        """Invalidate the price cache"""
        self._cache_valid = False
        self._price_cache = None
        self._cache_timestamp = None
        self._log_search_operation("CACHE", 
                                 "Cache invalidated", 
                                 -1, 0, "info")
    
    # ========== LOGGING METHODS ==========
    
    def _log_search_operation(self, operation: str, message: str = "", 
                            results_count: int = 0, search_time: float = 0.0,
                            level: str = "info", error_msg: str = ""):
        """Log search operation with unified format"""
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
            
            log_line = f"[{timestamp}] [SEARCH] {prefix}: {operation}"
            
            if message:
                log_line += f" - {message}"
            
            if results_count >= 0:
                log_line += f" | Results: {results_count}"
            
            if search_time > 0:
                log_line += f" | Time: {search_time:.2f}ms"
            
            if error_msg:
                log_line += f" | Error: {error_msg}"
            
            # Save to activity.log
            logs_dir = "ds/project/logs"
            os.makedirs(logs_dir, exist_ok=True)
            
            log_file = os.path.join(logs_dir, "activity.log")
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')
            
            # Print to console with colors for terminal
            if level == "success":
                print(f"\033[92m[SEARCH] Success: {operation}\033[0m")
                if message:
                    print(f" {message}")
            elif level == "error":
                print(f"\033[91m[SEARCH] Error: {operation}\033[0m")
                if message:
                    print(f" {message}")
            elif level == "warning":
                print(f"\033[93m[SEARCH] Warning: {operation}\033[0m")
                if message:
                    print(f" {message}")
            else:
                print(f"\033[94m[SEARCH] Info: {operation}\033[0m")
                if message:
                    print(f" {message}")
            
        except Exception as e:
            print(f"\033[91mSearch logging error: {e}\033[0m")
    
    # ========== VALIDATION METHODS ==========
    
    def _validate_string_input(self, input_str: str, field_name: str) -> bool:
        if not isinstance(input_str, str):
            self._log_search_operation("VALIDATION", 
                                     f"{field_name} must be a string", 
                                     0, 0, "error")
            return False
        
        if len(input_str.strip()) == 0:
            self._log_search_operation("VALIDATION", 
                                     f"{field_name} cannot be empty", 
                                     0, 0, "error")
            return False
        
        return True
    
    def _validate_price_inputs(self, min_price: int, max_price: int) -> bool:
        if not isinstance(min_price, (int, float)) or not isinstance(max_price, (int, float)):
            self._log_search_operation("VALIDATION", 
                                     "Price values must be numbers", 
                                     0, 0, "error")
            return False
        
        if min_price < 0 or max_price < 0:
            self._log_search_operation("VALIDATION", 
                                     "Price cannot be negative", 
                                     0, 0, "error")
            return False
        
        return True
    
    # ========== HELPER METHODS ==========
    
    @staticmethod
    def _strings_equal_case_insensitive(str1: str, str2: str) -> bool:
        if len(str1) != len(str2):
            return False
        
        for i in range(len(str1)):
            char1 = str1[i]
            char2 = str2[i]
            
            if 'A' <= char1 <= 'Z':
                char1 = chr(ord(char1) + 32)
            if 'A' <= char2 <= 'Z':
                char2 = chr(ord(char2) + 32)
            
            if char1 != char2:
                return False
        
        return True
    
    @staticmethod
    def _string_contains_manual(text: str, pattern: str) -> bool:
        text_lower = text.lower()
        pattern_lower = pattern.lower()
        
        text_len = len(text_lower)
        pattern_len = len(pattern_lower)
        
        if pattern_len == 0:
            return True
        if pattern_len > text_len:
            return False
        
        for i in range(text_len - pattern_len + 1):
            match = True
            for j in range(pattern_len):
                if text_lower[i + j] != pattern_lower[j]:
                    match = False
                    break
            if match:
                return True
        
        return False
    
    # ========== CORE SEARCH METHODS ==========
    
    def search_by_brand(self, brand: str) -> List:
        """Search products by brand (exact match, case-insensitive)"""
        try:
            if not self._validate_string_input(brand, "Brand"):
                return []
            
            start_time = time.time()
            all_products = self.product_tree.get_all()
            
            if not all_products:
                search_time = (time.time() - start_time) * 1000
                self._log_search_operation("BRAND_SEARCH", 
                                         f"No products in system", 
                                         0, search_time, "warning")
                return []
            
            results = []
            for product in all_products:
                if self._strings_equal_case_insensitive(product.brand, brand):
                    results.append(product)
            
            search_time = (time.time() - start_time) * 1000
            
            if results:
                self._log_search_operation("BRAND_SEARCH", 
                                         f"Found products for brand: {brand}", 
                                         len(results), search_time, "success")
            else:
                self._log_search_operation("BRAND_SEARCH", 
                                         f"No products found for brand: {brand}", 
                                         len(results), search_time, "warning")
            
            return results
            
        except Exception as e:
            self._log_search_operation("ERROR", 
                                     f"Brand search failed for: {brand}",
                                     0, 0, "error", 
                                     f"Exception: {str(e)}")
            return []
    
    def search_by_model(self, model: str) -> List:
        """Search products by model (partial match, case-insensitive)"""
        try:
            if not self._validate_string_input(model, "Model"):
                return []
            
            start_time = time.time()
            all_products = self.product_tree.get_all()
            
            if not all_products:
                search_time = (time.time() - start_time) * 1000
                self._log_search_operation("MODEL_SEARCH", 
                                         f"No products in system", 
                                         0, search_time, "warning")
                return []
            
            results = []
            for product in all_products:
                if self._string_contains_manual(product.model, model):
                    results.append(product)
            
            search_time = (time.time() - start_time) * 1000
            
            if results:
                self._log_search_operation("MODEL_SEARCH", 
                                         f"Found products containing model: {model}", 
                                         len(results), search_time, "success")
            else:
                self._log_search_operation("MODEL_SEARCH", 
                                         f"No products found containing model: {model}", 
                                         len(results), search_time, "warning")
            
            return results
            
        except Exception as e:
            self._log_search_operation("ERROR", 
                                     f"Model search failed for: {model}",
                                     0, 0, "error", 
                                     f"Exception: {str(e)}")
            return []
    
    def search_by_price_range(self, min_price: int, max_price: int) -> List:
        """Search products within price range (inclusive)"""
        try:
            if not self._validate_price_inputs(min_price, max_price):
                return []
            
            if min_price > max_price:
                self._log_search_operation("PRICE_SEARCH", 
                                         f"Fixed price range: {min_price} > {max_price}", 
                                         0, 0, "warning")
                min_price, max_price = max_price, min_price
            
            start_time = time.time()
            total_products = self.product_tree.count()
            
            if total_products < 20:
                # Linear search for small datasets
                all_products = self.product_tree.get_all()
                results = []
                
                for product in all_products:
                    if min_price <= product.price <= max_price:
                        results.append(product)
                
                search_time = (time.time() - start_time) * 1000
                
                if results:
                    self._log_search_operation("PRICE_SEARCH", 
                                             f"Found products in price range {min_price:,} - {max_price:,} (Linear)", 
                                             len(results), search_time, "success")
                else:
                    self._log_search_operation("PRICE_SEARCH", 
                                             f"No products in price range {min_price:,} - {max_price:,}", 
                                             len(results), search_time, "warning")
                
                return results
            else:
                # Binary search for larger datasets
                sorted_products = self._get_cached_sorted_products()
                
                if not sorted_products:
                    all_products = self.product_tree.get_all()
                    results = []
                    
                    for product in all_products:
                        if min_price <= product.price <= max_price:
                            results.append(product)
                    
                    search_time = (time.time() - start_time) * 1000
                    
                    if results:
                        self._log_search_operation("PRICE_SEARCH", 
                                                 f"Found products in price range {min_price:,} - {max_price:,} (Linear - fallback)", 
                                                 len(results), search_time, "success")
                    else:
                        self._log_search_operation("PRICE_SEARCH", 
                                                 f"No products in price range {min_price:,} - {max_price:,}", 
                                                 len(results), search_time, "warning")
                    
                    return results
                
                start_idx = self._binary_search_lower_bound(sorted_products, min_price)
                
                if start_idx == -1:
                    search_time = (time.time() - start_time) * 1000
                    self._log_search_operation("PRICE_SEARCH", 
                                             f"No products in price range {min_price:,} - {max_price:,} (Binary)", 
                                             0, search_time, "warning")
                    return []
                
                results = []
                for i in range(start_idx, len(sorted_products)):
                    if sorted_products[i].price <= max_price:
                        results.append(sorted_products[i])
                    else:
                        break
                
                search_time = (time.time() - start_time) * 1000
                
                if results:
                    self._log_search_operation("PRICE_SEARCH", 
                                             f"Found products in price range {min_price:,} - {max_price:,} (Binary)", 
                                             len(results), search_time, "success")
                else:
                    self._log_search_operation("PRICE_SEARCH", 
                                             f"No products in price range {min_price:,} - {max_price:,}", 
                                             len(results), search_time, "warning")
                
                return results
            
        except Exception as e:
            self._log_search_operation("ERROR", 
                                     f"Price search failed for range: {min_price}-{max_price}",
                                     0, 0, "error", 
                                     f"Exception: {str(e)}")
            return []
    
    # ========== SEARCH ALGORITHMS ==========
    
    def _merge_sort_by_price(self, products: List) -> List:
        """Manual implementation of merge sort by price"""
        if len(products) <= 1:
            return products
        
        mid = len(products) // 2
        left = products[:mid]
        right = products[mid:]
        
        left_sorted = self._merge_sort_by_price(left)
        right_sorted = self._merge_sort_by_price(right)
        
        return self._merge_by_price(left_sorted, right_sorted)
    
    @staticmethod
    def _merge_by_price(left: List, right: List) -> List:
        """Merge two sorted lists by price"""
        result = []
        i = j = 0
        
        while i < len(left) and j < len(right):
            if left[i].price <= right[j].price:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        
        result.extend(left[i:])
        result.extend(right[j:])
        
        return result
    
    @staticmethod
    def _binary_search_lower_bound(products: List, target_price: int) -> int:
        """Binary search to find first index where price >= target_price"""
        if not products:
            return -1
        
        left, right = 0, len(products) - 1
        result = -1
        
        while left <= right:
            mid = left + (right - left) // 2
            
            if products[mid].price >= target_price:
                result = mid
                right = mid - 1
            else:
                left = mid + 1
        
        return result
    
    # ========== UTILITY METHODS ==========
    
    def display_search_results(self, results: List, title: str = "Search Results"):
        """Display search results in a readable format"""
        if not results:
            print(f"\nInfo: No products found for '{title}'")
            return
        
        print(f"\nSuccess: Found {len(results)} products")
        print(f"Search Criteria: {title}")
        print("-" * 60)
        
        for i, product in enumerate(results, 1):
            print(f"{i}. {product.full_name()}")
            print(f" Price: {product.price:,} Toman")
            print(f" RAM: {product.ram}GB | Storage: {product.storage}GB")
            print(f" Brand: {product.brand} | Model: {product.model}")
            
            if i <= 3:
                if hasattr(product, 'rating') and product.rating > 0:
                    print(f" Rating: {product.rating}/5.0")
                if hasattr(product, 'sold_count') and product.sold_count > 0:
                    print(f" Sold: {product.sold_count} units")
            
            print()
    
    def clear_search_cache(self):
        """Clear all search caches"""
        self.invalidate_cache()
        print("Info: Search cache cleared")
