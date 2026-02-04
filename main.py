import os
import sys
import time
from datetime import datetime
from typing import List, Optional, Dict, Any
from system.recommender import Recommender
from data_structure.sort import SortEngine


# Set base project path
BASE_PATH = os.path.join(os.getcwd())
STORAGE_PATH = os.path.join(BASE_PATH, "storage")
LOGS_PATH = os.path.join(BASE_PATH, "logs")

# Create directories if they don't exist
os.makedirs(STORAGE_PATH, exist_ok=True)
os.makedirs(LOGS_PATH, exist_ok=True)

# Color codes with consistent styling
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    
    @staticmethod
    def error(text: str) -> str:
        return f"{Colors.RED}Error: {text}{Colors.RESET}"
    
    @staticmethod
    def success(text: str) -> str:
        return f"{Colors.GREEN}Success: {text}{Colors.RESET}"
    
    @staticmethod
    def warning(text: str) -> str:
        return f"{Colors.YELLOW}Warning: {text}{Colors.RESET}"
    
    @staticmethod
    def info(text: str) -> str:
        return f"{Colors.BLUE}Info: {text}{Colors.RESET}"
    
    @staticmethod
    def prompt(text: str) -> str:
        return f"\033[1m{text}\033[0m"


class TerminalUI:
    """Terminal UI with unified message system"""
    
    def __init__(self):
        self.input_history = []
    
    @staticmethod
    def clear():
        """Clear terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    @staticmethod
    def separator(length: int = 60):
        """Print separator line"""
        print("\n" + "=" * length)
    
    def header(self, title: str):
        """Display section header"""
        self.clear()
        self.separator()
        print(f" {title}")
        self.separator()
        print()
    
    def menu(self, title: str, options: List[str]) -> int:
        """Display menu and get user choice"""
        print(f"\n{Colors.prompt(title)}:")
        for i, option in enumerate(options, 1):
            print(f" {i}. {option}")
        
        while True:
            try:
                choice = input(f"\nEnter choice (1-{len(options)}): ").strip()
                if not choice:
                    return -1
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(options):
                    return choice_num
                
                # Show error with delay
                print(Colors.error(f"Please enter a number between 1 and {len(options)}"))
                time.sleep(2)
                print("\033[F\033[K\033[F\033[K", end="") # Clear error lines
                
            except ValueError:
                print(Colors.error("Invalid input. Please enter a number."))
                time.sleep(2)
                print("\033[F\033[K\033[F\033[K", end="")
            except (EOFError, KeyboardInterrupt):
                return -1
    
    def get_input(self, prompt: str, required: bool = True, 
                  input_type: type = str, validation_func=None,
                  clear_error: bool = True) -> Any:
        """Get validated user input with error display delay"""
        while True:
            try:
                value = input(f"{Colors.prompt(prompt)}: ").strip()
                self.input_history.append(f"{prompt}: {value}")
                
                # Check if required
                if required and not value:
                    print(Colors.error("This field is required."))
                    if clear_error:
                        time.sleep(2)
                        print("\033[F\033[K\033[F\033[K", end="")
                    continue
                
                # Convert type with validation
                try:
                    if input_type == int:
                        converted = int(value)
                        if converted < 0:
                            print(Colors.error("Value cannot be negative."))
                            if clear_error:
                                time.sleep(2)
                                print("\033[F\033[K\033[F\033[K", end="")
                            continue
                    elif input_type == float:
                        converted = float(value)
                        if converted < 0:
                            print(Colors.error("Value cannot be negative."))
                            if clear_error:
                                time.sleep(2)
                                print("\033[F\033[K\033[F\033[K", end="")
                            continue
                    else:
                        converted = value
                except ValueError:
                    print(Colors.error(f"Invalid input. Expected {input_type.__name__}."))
                    if clear_error:
                        time.sleep(2)
                        print("\033[F\033[K\033[F\033[K", end="")
                    continue
                
                # Additional validation if provided
                if validation_func:
                    is_valid, error_msg = validation_func(converted)
                    if not is_valid:
                        print(Colors.error(error_msg))
                        if clear_error:
                            time.sleep(2)
                            print("\033[F\033[K\033[F\033[K", end="")
                        continue
                
                return converted
                
            except (EOFError, KeyboardInterrupt):
                raise
    
    def confirm(self, prompt: str) -> bool:
        """Confirm action with consistent formatting"""
        response = input(f"{Colors.prompt(prompt + ' (y/n)')}: ").strip().lower()
        return response in ['y', 'yes']
    
    def show_loading(self, text: str = "Processing"):
        """Show loading animation"""
        for i in range(3):
            print(f"\r{text}{'.' * (i + 1)}", end="", flush=True)
            time.sleep(0.3)
        print(f"\r{text}... Done!", flush=True)
    
    def show_message(self, msg_type: str, text: str):
        """Show unified message"""
        if msg_type == "error":
            print(Colors.error(text))
        elif msg_type == "success":
            print(Colors.success(text))
        elif msg_type == "warning":
            print(Colors.warning(text))
        elif msg_type == "info":
            print(Colors.info(text))
    
    def clear_lines(self, num_lines: int = 1):
        """Clear specified number of lines"""
        for _ in range(num_lines):
            print("\033[F\033[K", end="")


class StoreXSystem:
    """Main StoreX System Controller"""
    
    def __init__(self):
        self.ui = TerminalUI()
        self.session_logs = []

        print(Colors.info("Initializing StoreX System..."))
        time.sleep(1)
        
        # Initialize components
        try:
            from data_structure.product_tree import ProductTree
            from data_structure.search import SearchEngine
            
            self.product_tree = ProductTree()
            self.search_engine = SearchEngine(self.product_tree)
            self.sort_engine = SortEngine()
            
            # Load data if available
            data_file = os.path.join(STORAGE_PATH, "products.json")
            if os.path.exists(data_file):
                self.ui.show_loading("Loading data from storage")
                if self.product_tree.load(data_file):
                    self.ui.show_message("success", f"Loaded {self.product_tree.count()} products")
                else:
                    self.ui.show_message("error", "Failed to load data file")
            else:
                self.ui.show_message("info", "No data file found. Starting with empty system.")
                
        except ImportError as e:
            self.ui.show_message("error", f"Module import error: {e}")
            self.ui.show_message("warning", "Using mock components for demonstration.")
            self._init_mock_components()
        
        time.sleep(1)

        # ---- recommender ----
        try:
            if hasattr(self, "product_tree"):
                from system.recommender import Recommender
                self.recommender = Recommender(self.product_tree)
            else:
                self.recommender = None
        except Exception:
            self.recommender = None

    
    def log(self, action: str, details: str = "", success: bool = True):
        """Log system activity"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {action}: {details}"
        
        self.session_logs.append(log_entry)
        
        # Save to file
        try:
            log_file = os.path.join(LOGS_PATH, "activity.log")
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry + "\n")
        except:
            pass
    
    def run(self):
        """Main program loop"""
        while True:
            self.ui.header("StoreX Management System")
            
            print(f"Total Products: {self.product_tree.count()}")
            print(f"Session Activities: {len(self.session_logs)}")
            self.ui.separator()
            
            choice = self.ui.menu("Main Menu", [
                "Product Management",
                "View All Products",
                "Search Products",
                "Sort Products",
                "System Logs & Statistics",
                "Save & Exit"
            ])
            
            if choice == 1:
                self.product_management()
            elif choice == 2:
                self.view_all_products()
            elif choice == 3:
                self.search_menu()
            elif choice == 4:
                self.sort_products_menu()
            elif choice == 5:
                self.view_logs()
            elif choice == 6 or choice == -1:
                self.exit_system()
    
    def product_management(self):
        """Product management submenu"""
        while True:
            self.ui.header("Product Management")
            
            choice = self.ui.menu("Product Operations", [
                "Add New Product (Complete Form)",
                "Delete Product",
                "Edit Product",
                "Search Product by ID",
                "View Product Statistics",
                "Back to Main Menu"
            ])
            
            if choice == 1:
                self.add_product_complete()
            elif choice == 2:
                self.delete_product()
            elif choice == 3:
                self.edit_product()
            elif choice == 4:
                self.search_product_by_id()
            elif choice == 5:
                self.view_product_stats()
            elif choice == 6 or choice == -1:
                break
    
    def add_product_complete(self):
        """Add a new product with ALL required fields"""
        self.ui.header("Add New Product - Complete Form")
        
        try:
            print("Please enter ALL required product details:\n")
            
            # Get ALL required fields from Product class
            product_id = self.ui.get_input(
                "Product ID (integer > 0)",
                input_type=int,
                validation_func=lambda x: (x > 0, "Product ID must be greater than 0")
            )
            
            if self.product_tree.exists(product_id):
                self.ui.show_message("error", f"Product ID {product_id} already exists")
                input("\nPress Enter to continue...")
                return
            
            brand = self.ui.get_input(
                "Brand",
                validation_func=lambda x: (
                    len(x.strip()) > 0 and len(x.strip()) <= 50,
                    "Brand must be 1-50 characters"
                )
            )
            
            model = self.ui.get_input(
                "Model",
                validation_func=lambda x: (
                    len(x.strip()) > 0 and len(x.strip()) <= 50,
                    "Model must be 1-50 characters"
                )
            )
            
            color = self.ui.get_input(
                "Color",
                validation_func=lambda x: (
                    len(x.strip()) > 0 and len(x.strip()) <= 30,
                    "Color must be 1-30 characters"
                )
            )
            
            weight = self.ui.get_input(
                "Weight (grams)",
                input_type=float,
                validation_func=lambda x: (x > 0, "Weight must be greater than 0")
            )
            
            processor = self.ui.get_input(
                "Processor",
                validation_func=lambda x: (
                    len(x.strip()) > 0 and len(x.strip()) <= 100,
                    "Processor must be 1-100 characters"
                )
            )
            
            camera = self.ui.get_input(
                "Camera",
                validation_func=lambda x: (
                    len(x.strip()) > 0 and len(x.strip()) <= 100,
                    "Camera must be 1-100 characters"
                )
            )
            
            ram = self.ui.get_input(
                "RAM (GB)",
                input_type=int,
                validation_func=lambda x: (x > 0, "RAM must be greater than 0")
            )
            
            storage = self.ui.get_input(
                "Storage (GB)",
                input_type=int,
                validation_func=lambda x: (x > 0, "Storage must be greater than 0")
            )
            
            battery = self.ui.get_input(
                "Battery (mAh)",
                input_type=int,
                validation_func=lambda x: (x > 0, "Battery must be greater than 0")
            )
            
            price = self.ui.get_input(
                "Price (Toman)",
                input_type=int,
                validation_func=lambda x: (x > 0, "Price must be greater than 0")
            )
            
            # Optional fields
            print("\n" + "="*60)
            print("Optional Fields (press Enter to use defaults):")
            print("="*60)
            
            rating_input = input("Rating (0.0-5.0, default 0.0): ").strip()
            rating = float(rating_input) if rating_input else 0.0
            if rating < 0 or rating > 5:
                self.ui.show_message("warning", "Rating must be 0-5. Using default 0.0")
                rating = 0.0
            
            sold_input = input("Sold Count (default 0): ").strip()
            sold_count = int(sold_input) if sold_input else 0
            if sold_count < 0:
                self.ui.show_message("warning", "Sold count cannot be negative. Using default 0")
                sold_count = 0
            
            # Create product with ALL fields
            from models.product import Product
            new_product = Product(
                product_id=product_id,
                brand=brand,
                model=model,
                color=color,
                weight=weight,
                processor=processor,
                camera=camera,
                ram=ram,
                storage=storage,
                battery=battery,
                price=price
            )
            
            # Set optional fields
            new_product.rating = rating
            new_product.sold_count = sold_count
            
            self.ui.show_loading("Adding product to database")
            
            if self.product_tree.insert(new_product):
                self.ui.show_message("success", "Product added successfully!")
                
                # Display product summary
                print("\n" + "="*60)
                print("PRODUCT SUMMARY:")
                print("="*60)
                print(f" ID: {product_id}")
                print(f" Brand: {brand}")
                print(f" Model: {model}")
                print(f" Color: {color}")
                print(f" Weight: {weight}g")
                print(f" Processor: {processor}")
                print(f" Camera: {camera}")
                print(f" RAM: {ram}GB")
                print(f" Storage: {storage}GB")
                print(f" Battery: {battery}mAh")
                print(f" Price: {price:,} Toman")
                if rating > 0:
                    print(f" Rating: {rating}/5.0")
                if sold_count > 0:
                    print(f" Sold Count: {sold_count}")
                print("="*60)
                
                self.log("ADD_PRODUCT", f"ID:{product_id} {brand} {model}")
            else:
                self.ui.show_message("error", "Failed to add product. Check validation errors.")
                self.log("ADD_PRODUCT", f"Failed ID:{product_id}", False)
                
        except ValueError as e:
            self.ui.show_message("error", f"Input error: {e}")
            self.log("ADD_PRODUCT", f"Input error: {e}", False)
        except KeyboardInterrupt:
            self.ui.show_message("warning", "Product addition cancelled")
        except Exception as e:
            self.ui.show_message("error", f"Unexpected error: {e}")
            self.log("ADD_PRODUCT", f"Error: {e}", False)
        
        input("\nPress Enter to continue...")
    
    def delete_product(self):
        """Delete a product with error handling"""
        self.ui.header("Delete Product")
        
        try:
            product_id = self.ui.get_input(
                "Enter Product ID to delete",
                input_type=int,
                validation_func=lambda x: (x > 0, "Product ID must be positive")
            )
            
            self.ui.show_loading("Searching for product")
            product = self.product_tree.search(product_id)
            
            if not product:
                self.ui.show_message("error", f"Product ID {product_id} not found")
                self.log("DELETE_PRODUCT", f"ID:{product_id} not found", False)
                input("\nPress Enter to continue...")
                return
            
            self.ui.show_message("success", "Product found")
            print(f"\nProduct Information:")
            print(f" ID: {product.product_id}")
            print(f" Name: {product.full_name()}")
            print(f" Price: {product.price:,} Toman")
            
            if self.ui.confirm(f"\nAre you sure you want to delete this product?"):
                self.ui.show_loading("Deleting product")
                
                if self.product_tree.delete(product_id):
                    self.ui.show_message("success", "Product deleted successfully")
                    self.log("DELETE_PRODUCT", f"ID:{product_id} {product.full_name()}")
                else:
                    self.ui.show_message("error", "Failed to delete product")
                    self.log("DELETE_PRODUCT", f"Failed ID:{product_id}", False)
            else:
                self.ui.show_message("info", "Deletion cancelled")
                self.log("DELETE_PRODUCT", f"Cancelled ID:{product_id}")
                
        except ValueError:
            self.ui.show_message("error", "Product ID must be a number")
            self.log("DELETE_PRODUCT", "Invalid ID format", False)
        except Exception as e:
            self.ui.show_message("error", f"Error: {e}")
            self.log("DELETE_PRODUCT", f"Error: {e}", False)
        
        input("\nPress Enter to continue...")
    
    def edit_product(self):
        """Edit product information"""
        self.ui.header("Edit Product")
        
        try:
            product_id = self.ui.get_input(
                "Enter Product ID to edit",
                input_type=int,
                validation_func=lambda x: (x > 0, "Product ID must be positive")
            )
            
            self.ui.show_loading("Searching for product")
            product = self.product_tree.search(product_id)
            
            if not product:
                self.ui.show_message("error", f"Product ID {product_id} not found")
                self.log("EDIT_PRODUCT", f"ID:{product_id} not found", False)
                input("\nPress Enter to continue...")
                return
            
            self.ui.show_message("success", "Product found")
            
            print(f"\nCurrent Information:")
            fields = [
                ("Brand", "brand", str),
                ("Model", "model", str),
                ("Color", "color", str),
                ("Weight (grams)", "weight", float),
                ("Processor", "processor", str),
                ("Camera", "camera", str),
                ("RAM (GB)", "ram", int),
                ("Storage (GB)", "storage", int),
                ("Battery (mAh)", "battery", int),
                ("Price (Toman)", "price", int),
                ("Rating (0-5)", "rating", float),
                ("Sold Count", "sold_count", int)
            ]
            
            for i, (display_name, attr_name, attr_type) in enumerate(fields, 1):
                value = getattr(product, attr_name, "")
                if attr_type in [int, float] and isinstance(value, (int, float)):
                    if attr_name == "price":
                        print(f" {i}. {display_name}: {value:,}")
                    else:
                        print(f" {i}. {display_name}: {value}")
                else:
                    print(f" {i}. {display_name}: {value}")
            print("\n")
            choice = self.ui.get_input(
                "Enter field number to edit",
                input_type=int,
                validation_func=lambda x: (1 <= x <= len(fields), 
                                         f"Enter a number 1-{len(fields)}")
            )
            
            display_name, field_name, field_type = fields[choice - 1]
            
            if field_type == float:
                new_value = self.ui.get_input(
                    f"New {display_name}",
                    input_type=float,
                    validation_func=lambda x: (
                        (0 <= x <= 5) if field_name == "rating" else (x > 0),
                        "Rating must be 0-5" if field_name == "rating" else "Value must be positive"
                    )
                )
            elif field_type == int:
                new_value = self.ui.get_input(
                    f"New {display_name}",
                    input_type=int,
                    validation_func=lambda x: (x > 0, "Value must be positive")
                )
            else:
                new_value = self.ui.get_input(
                    f"New {display_name}",
                    validation_func=lambda x: (
                        len(x.strip()) > 0,
                        "Field cannot be empty"
                    )
                )
            
            self.ui.show_loading("Updating product")
            
            if self.product_tree.update(product_id, **{field_name: new_value}):
                self.ui.show_message("success", f"{display_name} updated successfully")
                print(f" New value: {new_value}")
                self.log("EDIT_PRODUCT", f"ID:{product_id} {field_name}={new_value}")
            else:
                self.ui.show_message("error", "Failed to update product")
                self.log("EDIT_PRODUCT", f"Failed ID:{product_id}", False)
                
        except ValueError as e:
            self.ui.show_message("error", f"Input error: {e}")
            self.log("EDIT_PRODUCT", f"Input error: {e}", False)
        except Exception as e:
            self.ui.show_message("error", f"Error: {e}")
            self.log("EDIT_PRODUCT", f"Error: {e}", False)
        
        input("\nPress Enter to continue...")
    
    def search_product_by_id(self):
        """Search for product by ID"""
        self.ui.header("Search Product by ID")
        
        try:
            product_id = self.ui.get_input(
                "Enter Product ID",
                input_type=int,
                validation_func=lambda x: (x > 0, "Product ID must be positive")
            )
            
            self.ui.show_loading("Searching database")
            product = self.product_tree.search(product_id)
            
            if product:
                self.ui.show_message("success", "Product found")
                
                print(f"\nProduct Details:")
                print(f" ID: {product.product_id}")
                print(f" Name: {product.full_name()}")
                print(f" Brand: {product.brand}")
                print(f" Model: {product.model}")
                print(f" Color: {product.color}")
                print(f" Weight: {product.weight}g")
                print(f" Processor: {product.processor}")
                print(f" Camera: {product.camera}")
                print(f" RAM: {product.ram}GB")
                print(f" Storage: {product.storage}GB")
                print(f" Battery: {product.battery}mAh")
                print(f" Price: {product.price:,} Toman")
                print(f" Rating: {product.rating}/5.0")
                print(f" Sold Count: {product.sold_count}")
                
                self.log("SEARCH_BY_ID", f"ID:{product_id} found")
            else:
                self.ui.show_message("error", f"Product ID {product_id} not found")
                self.log("SEARCH_BY_ID", f"ID:{product_id} not found", False)
                
        except ValueError:
            self.ui.show_message("error", "Product ID must be a number")
            self.log("SEARCH_BY_ID", "Invalid ID format", False)
        
        input("\nPress Enter to continue...")
    
    def view_product_stats(self):
        """View product statistics"""
        self.ui.header("Product Statistics")
        
        stats = self.product_tree.get_stats()
        
        print("System Statistics:")
        print(f" Total Products: {stats.get('total_products', 0)}")
        print(f" Tree Height: {stats.get('tree_height', 0)}")
        print(f" Unique Brands: {stats.get('unique_names', 0)}")
        
        # Calculate price statistics if there are products
        products = self.product_tree.get_all()
        if products:
            prices = [p.price for p in products]
            avg_price = sum(prices) / len(prices)
            print(f" Average Price: {avg_price:,.0f} Toman")
            print(f" Min Price: {min(prices):,} Toman")
            print(f" Max Price: {max(prices):,} Toman")
        
        input("\nPress Enter to continue...")
    
    def search_menu(self):
        """Search products menu"""
        while True:
            self.ui.header("Search Products")
            
            choice = self.ui.menu("Search Options", [
                "Search by Brand",
                "Search by Model",
                "Search by Price Range",
                "Back to Main Menu"
            ])
            
            if choice == 1:
                self.search_by_brand()
            elif choice == 2:
                self.search_by_model()
            elif choice == 3:
                self.search_by_price_range()
            elif choice == 4 or choice == -1:
                break
    
    def search_by_brand(self):
        """Search products by brand"""
        self.ui.header("Search by Brand")
        
        brand = self.ui.get_input(
            "Enter brand name",
            validation_func=lambda x: (len(x.strip()) > 0, "Brand name cannot be empty")
        )
        
        self.ui.show_loading(f"Searching for {brand} products")
        results = self.search_engine.search_by_brand(brand)
        
        self.display_search_results(results, f"Brand: {brand}")
        self.log("SEARCH_BRAND", f"'{brand}' - {len(results)} results")

        # ---- suggestions ----
        try:
            if hasattr(self, "recommender") and self.recommender:
                suggestions = self.recommender.suggest(results, k=2)
                if suggestions:
                    print("\n" + "=" * 60)
                    print(" Suggested Products:")
                    print("=" * 60)
                    for i, p in enumerate(suggestions, 1):
                        name = p.full_name() if hasattr(p, "full_name") else str(p)
                        price = getattr(p, "price", 0)
                        print(f"{i:2}. {name:30} | {price:12,}")
        except Exception:
            pass

        
        input("\nPress Enter to continue...")
    
    def search_by_model(self):
        """Search products by model"""
        self.ui.header("Search by Model")
        
        model = self.ui.get_input(
            "Enter model name",
            validation_func=lambda x: (len(x.strip()) > 0, "Model name cannot be empty")
        )
        
        self.ui.show_loading(f"Searching for {model} models")
        results = self.search_engine.search_by_model(model)
        
        self.display_search_results(results, f"Model: {model}")
        self.log("SEARCH_MODEL", f"'{model}' - {len(results)} results")

        # ---- suggestions ----
        try:
            if hasattr(self, "recommender") and self.recommender:
                suggestions = self.recommender.suggest(results, k=2)
                if suggestions:
                    print("\n" + "=" * 60)
                    print(" Suggested Products:")
                    print("=" * 60)
                    for i, p in enumerate(suggestions, 1):
                        name = p.full_name() if hasattr(p, "full_name") else str(p)
                        price = getattr(p, "price", 0)
                        print(f"{i:2}. {name:30} | {price:12,}")
        except Exception:
            pass

        input("\nPress Enter to continue...")
    
    def search_by_price_range(self):
        """Search products by price range"""
        self.ui.header("Search by Price Range")
        
        try:
            min_price = self.ui.get_input(
                "Minimum price (Toman)",
                input_type=int,
                validation_func=lambda x: (x >= 0, "Price cannot be negative")
            )
            
            max_price = self.ui.get_input(
                "Maximum price (Toman)",
                input_type=int,
                validation_func=lambda x: (x >= 0, "Price cannot be negative")
            )
            
            if min_price > max_price:
                min_price, max_price = max_price, min_price
                self.ui.show_message("warning", "Price range corrected (min > max)")
            
            self.ui.show_loading(f"Searching {min_price:,} - {max_price:,} Toman")
            results = self.search_engine.search_by_price_range(min_price, max_price)
            
            self.display_search_results(results, f"Price: {min_price:,} - {max_price:,} Toman")
            self.log("SEARCH_PRICE", f"{min_price}-{max_price} - {len(results)} results")
            
        except ValueError:
            self.ui.show_message("error", "Price must be a number")
            self.log("SEARCH_PRICE", "Invalid price format", False)

        # ---- suggestions ----
        try:
            if hasattr(self, "recommender") and self.recommender:
                suggestions = self.recommender.suggest(results, k=2)
                if suggestions:
                    print("\n" + "=" * 60)
                    print(" Suggested Products:")
                    print("=" * 60)
                    for i, p in enumerate(suggestions, 1):
                        name = p.full_name() if hasattr(p, "full_name") else str(p)
                        price = getattr(p, "price", 0)
                        print(f"{i:2}. {name:30} | {price:12,}")
        except Exception:
            pass
        
        input("\nPress Enter to continue...")
    
    def display_search_results(self, results: List, title: str):
        """Display search results"""
        if not results:
            self.ui.show_message("info", f"No products found for: {title}")
            return
        
        self.ui.show_message("success", f"Found {len(results)} products")
        print(f"\n{title}:")
        print("-" * 60)
        
        for i, product in enumerate(results[:10], 1):
            print(f"{i:2}. {product.full_name():30} | {product.price:12,} Toman")
        
        if len(results) > 10:
            self.ui.show_message("info", f"... and {len(results) - 10} more products")
    
    def sort_products_menu(self):
        """Sort products menu"""
        while True:
            self.ui.header("Sort Products")
            
            choice = self.ui.menu("Sort Options", [
                "Sort by Price",
                "Sort by RAM",
                "Sort by Storage",
                "Back to Main Menu"
            ])
            
            if choice == 1:
                self.sort_by_price()
            elif choice == 2:
                self.sort_by_ram()
            elif choice == 3:
                self.sort_by_storage()
            elif choice == 4 or choice == -1:
                break
    
    def sort_by_price(self):
        """Sort products by price"""
        self.ui.header("Sort by Price")
        
        try:
            ascending = self.ui.confirm("Sort in ascending order?")
            
            self.ui.show_loading("Sorting products by price")
            products = self.product_tree.get_all()
            
            if not products:
                self.ui.show_message("info", "No products to sort")
                input("\nPress Enter to continue...")
                return
            
            sorted_products = self.sort_engine.sort_by_price(products, ascending)
            
            direction = "ascending" if ascending else "descending"
            self.ui.show_message("success", f"Sorted {len(sorted_products)} products by price ({direction})")
            
            # Display results
            self.display_sort_results(sorted_products, "price", ascending)
            self.log("SORT_BY_PRICE", f"{direction} - {len(sorted_products)} products")
                
        except Exception as e:
            self.ui.show_message("error", f"Sorting error: {e}")
            self.log("SORT_BY_PRICE", f"Error: {e}", False)
        
        input("\nPress Enter to continue...")
    
    def sort_by_ram(self):
        """Sort products by RAM"""
        self.ui.header("Sort by RAM")
        
        try:
            ascending = self.ui.confirm("Sort in ascending order?")
            
            self.ui.show_loading("Sorting products by RAM")
            products = self.product_tree.get_all()
            
            if not products:
                self.ui.show_message("info", "No products to sort")
                input("\nPress Enter to continue...")
                return
            
            sorted_products = self.sort_engine.sort_by_ram(products, ascending)
            
            direction = "ascending" if ascending else "descending"
            self.ui.show_message("success", f"Sorted {len(sorted_products)} products by RAM ({direction})")
            
            # Display results
            self.display_sort_results(sorted_products, "ram", ascending)
            self.log("SORT_BY_RAM", f"{direction} - {len(sorted_products)} products")
                
        except Exception as e:
            self.ui.show_message("error", f"Sorting error: {e}")
            self.log("SORT_BY_RAM", f"Error: {e}", False)
        
        input("\nPress Enter to continue...")
    
    def sort_by_storage(self):
        """Sort products by storage"""
        self.ui.header("Sort by Storage")
        
        try:
            ascending = self.ui.confirm("Sort in ascending order?")
            
            self.ui.show_loading("Sorting products by storage")
            products = self.product_tree.get_all()
            
            if not products:
                self.ui.show_message("info", "No products to sort")
                input("\nPress Enter to continue...")
                return
            
            sorted_products = self.sort_engine.sort_by_storage(products, ascending)
            
            direction = "ascending" if ascending else "descending"
            self.ui.show_message("success", f"Sorted {len(sorted_products)} products by storage ({direction})")
            
            # Display results
            self.display_sort_results(sorted_products, "storage", ascending)
            self.log("SORT_BY_STORAGE", f"{direction} - {len(sorted_products)} products")
                
        except Exception as e:
            self.ui.show_message("error", f"Sorting error: {e}")
            self.log("SORT_BY_STORAGE", f"Error: {e}", False)
        
        input("\nPress Enter to continue...")
    
    def display_sort_results(self, products: List, criteria: str, ascending: bool):
        """Display sort results"""
        if not products:
            self.ui.show_message("info", "No products to display")
            return
        
        direction = "ascending" if ascending else "descending"
        print(f"\nSorted by {criteria} ({direction}):")
        print("-" * 60)
        
        for i, product in enumerate(products[:20], 1):
            if criteria == "price":
                value = f"{product.price:,} Toman"
            elif criteria == "ram":
                value = f"{product.ram}GB"
            elif criteria == "storage":
                value = f"{product.storage}GB"
            
            print(f"{i:2}. {product.full_name():30} | {criteria}: {value:15}")
        
        if len(products) > 20:
            self.ui.show_message("info", f"... and {len(products) - 20} more products")
    
    def view_all_products(self):
        """View all products in system"""
        self.ui.header("All Products")
        
        self.ui.show_loading("Loading all products")
        products = self.product_tree.get_all()
        
        if not products:
            self.ui.show_message("info", "No products in system.")
            self.log("VIEW_ALL", "No products")
        else:
            self.ui.show_message("success", f"Total products: {len(products)}")
            
            # Group by brand
            brands = {}
            for product in products:
                brand = product.brand
                if brand not in brands:
                    brands[brand] = []
                brands[brand].append(product)
            
            for brand, brand_products in brands.items():
                print(f"\n{brand} ({len(brand_products)}):")
                print("-" * 40)
                
                for product in brand_products:
                    print(f" {product.product_id:4} | {product.model:20} | {product.price:12,} Toman")
            
            self.log("VIEW_ALL", f"{len(products)} products displayed")
        
        input("\nPress Enter to continue...")
    
    def view_logs(self):
        """View system logs"""
        self.ui.header("System Logs & Statistics")
        
        stats = self.product_tree.get_stats()
        
        print("System Statistics:")
        print(f" Total Products: {stats.get('total_products', 0)}")
        print(f" Tree Height: {stats.get('tree_height', 0)}")
        print(f" Unique Brands: {stats.get('unique_names', 0)}")
        print(f" Session Activities: {len(self.session_logs)}")
        
        if self.session_logs:
            print(f"\nRecent Activities (last 10):")
            print("-" * 80)
            
            for log in self.session_logs[-10:]:
                if "SUCCESS" in log or "Added" in log or "Loaded" in log:
                    print(Colors.success(f" {log}"))
                elif "FAILED" in log or "Error" in log or "Failed" in log:
                    print(Colors.error(f" {log}"))
                else:
                    print(f" {log}")
        
        input("\nPress Enter to continue...")
    
    def exit_system(self):
        """Exit the system"""
        self.ui.header("Exit System")
        
        print("Session Summary:")
        print(f" Products in database: {self.product_tree.count()}")
        print(f" Session activities: {len(self.session_logs)}")
        print(f" Tree height: {self.product_tree.get_stats().get('tree_height', 0)}")
        
        if self.ui.confirm("\nSave changes before exiting?"):
            try:
                data_file = os.path.join(STORAGE_PATH, "products.json")
                self.ui.show_loading("Saving database")
                
                if self.product_tree.save(data_file):
                    self.ui.show_message("success", "Database saved successfully")
                    self.log("SYSTEM_EXIT", "Exit with save")
                else:
                    self.ui.show_message("error", "Failed to save database")
                    self.log("SYSTEM_EXIT", "Exit with save failed", False)
            except Exception as e:
                self.ui.show_message("error", f"Save error: {e}")
                self.log("SYSTEM_EXIT", f"Save error: {e}", False)
        else:
            self.ui.show_message("warning", "Changes not saved")
            self.log("SYSTEM_EXIT", "Exit without save")
        
        print(Colors.info("\nThank you for using StoreX."))
        print(Colors.info("Goodbye!"))
        
        time.sleep(2)
        sys.exit(0)
    
    def _init_mock_components(self):
        """Initialize mock components for testing"""
        class MockProduct:
            def __init__(self, **kwargs):
                for k, v in kwargs.items():
                    setattr(self, k, v)
            
            def full_name(self):
                return f"{getattr(self, 'brand', '')} {getattr(self, 'model', '')}"
        
        class MockProductTree:
            def __init__(self):
                self.products = {}
                self._size = 0
            
            def insert(self, product):
                self.products[product.product_id] = product
                self._size += 1
                return True
            
            def search(self, product_id):
                return self.products.get(product_id)
            
            def delete(self, product_id):
                if product_id in self.products:
                    del self.products[product_id]
                    self._size -= 1
                    return True
                return False
            
            def update(self, product_id, **kwargs):
                product = self.search(product_id)
                if product:
                    for k, v in kwargs.items():
                        setattr(product, k, v)
                    return True
                return False
            
            def exists(self, product_id):
                return product_id in self.products
            
            def get_all(self):
                return list(self.products.values())
            
            def count(self):
                return self._size
            
            def get_stats(self):
                return {
                    'total_products': self._size,
                    'tree_height': 0,
                    'unique_names': len(set(p.brand for p in self.products.values()))
                }
            
            def load(self, filename):
                return True
            
            def save(self, filename):
                return True
        
        class MockSearchEngine:
            def __init__(self, product_tree):
                self.tree = product_tree
            
            def search_by_brand(self, brand):
                return [p for p in self.tree.get_all() 
                       if hasattr(p, 'brand') and p.brand.lower() == brand.lower()]
            
            def search_by_model(self, model):
                return [p for p in self.tree.get_all() 
                       if hasattr(p, 'model') and model.lower() in p.model.lower()]
            
            def search_by_price_range(self, min_price, max_price):
                return [p for p in self.tree.get_all() 
                       if hasattr(p, 'price') and min_price <= p.price <= max_price]
        
        self.product_tree = MockProductTree()
        self.search_engine = MockSearchEngine(self.product_tree)
        self.sort_engine = SortEngine()
             
        # Add sample data
        sample_data = [
            {"product_id": 1, "brand": "Samsung", "model": "Galaxy S23", 
             "price": 35000000, "ram": 8, "storage": 256, "color": "Black",
             "weight": 168, "processor": "Snapdragon 8 Gen 2", 
             "camera": "50MP", "battery": 3900, "rating": 4.5, "sold_count": 1500},
            {"product_id": 2, "brand": "Apple", "model": "iPhone 15", 
             "price": 45000000, "ram": 6, "storage": 128, "color": "White",
             "weight": 171, "processor": "A16 Bionic", 
             "camera": "48MP", "battery": 3349, "rating": 4.7, "sold_count": 2000},
            {"product_id": 3, "brand": "Xiaomi", "model": "Redmi Note 12", 
             "price": 12000000, "ram": 6, "storage": 128, "color": "Blue",
             "weight": 188, "processor": "Snapdragon 4 Gen 1", 
             "camera": "48MP", "battery": 5000, "rating": 4.2, "sold_count": 5000},
        ]
        
        for data in sample_data:
            product = MockProduct(**data)
            self.product_tree.insert(product)
    

# Main entry point
if __name__ == "__main__":
    try:
        system = StoreXSystem()
        system.run()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.warning('Program terminated by user.')}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.error('Critical system error:')} {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
