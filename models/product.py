class Product:

    def __init__(
        self,
        product_id: int,
        brand: str,
        model: str,
        color: str,
        weight: float,        # grams
        processor: str,
        camera: str,
        ram: int,             # GB
        storage: int,         # GB
        battery: int,         # mAh
        price: int            # Toman
    ):
        self.product_id = product_id
        self.brand = brand
        self.model = model
        self.color = color
        self.weight = weight
        self.processor = processor
        self.camera = camera
        self.ram = ram
        self.storage = storage
        self.battery = battery
        self.price = price

        # Optional
        self.rating = 0.0
        self.sold_count = 0


    # Serialization helpers

    def to_dict(self) -> dict:
        
        # Product object to dictionary for JSON
        
        return {
            "product_id": self.product_id,
            "brand": self.brand,
            "model": self.model,
            "color": self.color,
            "weight": self.weight,
            "processor": self.processor,
            "camera": self.camera,
            "ram": self.ram,
            "storage": self.storage,
            "battery": self.battery,
            "price": self.price,
            "rating": self.rating,
            "sold_count": self.sold_count
        }

    @staticmethod
    def from_dict(data: dict):
        """
        Create Product object from dictionary (loaded from JSON).
        """
        product = Product(
            product_id=data["product_id"],
            brand=data["brand"],
            model=data["model"],
            color=data["color"],
            weight=data["weight"],
            processor=data["processor"],
            camera=data["camera"],
            ram=data["ram"],
            storage=data["storage"],
            battery=data["battery"],
            price=data["price"]
        )

        product.rating = data.get("rating", 0.0)
        product.sold_count = data.get("sold_count", 0)

        return product

    # For list view

    def full_name(self) -> str:

        #Brand and Model

        return f"{self.brand} {self.model}"

    def __str__(self) -> str:

        # Product info

        return (
            f"[{self.product_id}] {self.full_name()} | "
            f"RAM: {self.ram}GB | Storage: {self.storage}GB | "
            f"Battery: {self.battery}mAh | Price: {self.price}"
        )

    def __eq__(self, other) -> bool:
        if not isinstance(other, Product):
            return False
        return self.product_id == other.product_id
