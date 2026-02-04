# data_processing/vectorizor.py

import math


class Vectorizor:
    PRICE_WEIGHT = 1.5
    RAM_WEIGHT = 1.0
    STORAGE_WEIGHT = 1.0
    BATTERY_WEIGHT = 1.0

    @staticmethod
    def _min_max(products, attr):
        values = [getattr(p, attr) for p in products]
        return min(values), max(values)

    @staticmethod
    def normalize(value, min_val, max_val):
        if max_val == min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    @classmethod
    def vectorize(cls, product, min_max):
        price = cls.normalize(product.price, *min_max["price"]) * cls.PRICE_WEIGHT
        ram = cls.normalize(product.ram, *min_max["ram"]) * cls.RAM_WEIGHT
        storage = cls.normalize(product.storage, *min_max["storage"]) * cls.STORAGE_WEIGHT
        battery = cls.normalize(product.battery, *min_max["battery"]) * cls.BATTERY_WEIGHT

        return [price, ram, storage, battery]

    @staticmethod
    def euclidean(v1, v2):
        return math.sqrt(sum((a - b) ** 2 for a, b in zip(v1, v2)))
