import json
from models.product import Product
from data_structure.product_tree import ProductTree


class Store:
    def __init__(self):
        self.tree = ProductTree()
        self.db_path = "storage/db.json"
        self.load()

    def load(self):
        try:
            with open(self.db_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return

                data = json.loads(content)
                for item in data:
                    product = Product.from_dict(item)
                    self.tree.insert(product)

        except FileNotFoundError:
            pass
        except json.JSONDecodeError:
            print("⚠️ Warning: db.json is corrupted or invalid. Starting with empty database.")


    def save(self):
        products = self.get_all_products()
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump([p.to_dict() for p in products], f, indent=4)

    def add_product(self, product: Product):
        self.tree.insert(product)

    def remove_product(self, product_id: int):
        self.tree.delete(product_id)

    def update_product(self, product: Product):
        self.tree.delete(product.product_id)
        self.tree.insert(product)

    def get_product_by_id(self, product_id: int):
        return self.tree.search(product_id)

    def get_all_products(self):
        result = []
        self.tree._inorder(self.tree.root, result)
        return result
