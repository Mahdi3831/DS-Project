# system/recommender.py

import random
from data_processing.vectorizer import Vectorizor


class Recommender:
    def __init__(self, product_tree):
        self.product_tree = product_tree

    def _compute_min_max(self, products):
        return {
            "price": Vectorizor._min_max(products, "price"),
            "ram": Vectorizor._min_max(products, "ram"),
            "storage": Vectorizor._min_max(products, "storage"),
            "battery": Vectorizor._min_max(products, "battery"),
        }

    def _centroid(self, vectors):
        length = len(vectors[0])
        return [
            sum(v[i] for v in vectors) / len(vectors)
            for i in range(length)
        ]

    def suggest(self, search_results, k=2):
        all_products = self.product_tree.get_all()

        # Not found
        if not search_results:
            if len(all_products) <= k:
                return all_products
            return random.sample(all_products, k)

        # KNN
        min_max = self._compute_min_max(all_products)

        search_vectors = [
            Vectorizor.vectorize(p, min_max)
            for p in search_results
        ]

        centroid = self._centroid(search_vectors)

        distances = []
        for product in all_products:
            if product in search_results:
                continue

            vector = Vectorizor.vectorize(product, min_max)
            dist = Vectorizor.euclidean(vector, centroid)
            distances.append((dist, product))

        distances.sort(key=lambda x: x[0])

        return [p for _, p in distances[:k]]
