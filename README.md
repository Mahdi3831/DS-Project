# StoreX — CLI Mobile Store Management System

StoreX is a command-line inventory management system for mobile devices built in pure Python with zero external dependencies. Developed as the final project for the **Data Structures and Algorithms** course at **Iran University of Science and Technology (IUST)**, the project adheres to a strict design constraint: all core data structures, search routines, and sorting algorithms are implemented manually from scratch rather than relying on built-in search or sort utilities.

## Features

- **Product Management (CRUD):** Add, edit, delete, and list mobile devices with input validation and persistent JSON storage (`storage/products.json`).
- **Balanced Storage & Indexing:** Primary catalog backed by a self-balancing AVL tree (`ProductTree`) keyed by `product_id`, paired with an internal hash map index (`_name_index`) exposed via `ProductTree.get_by_name()` for fast name lookups.
- **Custom Search Engine:** Exact case-insensitive brand matching, manual substring matching for models, and adaptive price-range queries (linear scan for catalogs under 20 items; cached Merge Sort + lower-bound Binary Search with a 30-second TTL for larger catalogs).
- **Custom Sorting Engine:** Manual implementations of **Merge Sort** (price) and **Quick Sort** (RAM and storage) supporting ascending and descending order, with comparison and swap counters.
- **Similar-Product Recommender:** Suggests related devices after search queries by computing the centroid of matched products in a weighted, min-max normalized feature space (price, RAM, storage, battery) and ranking candidates by Euclidean distance (KNN).
- **Activity Logging & Statistics:** Records user operations to `logs/activity.log` and displays catalog metrics (product count, AVL tree height, and price summary).

## Data Structures & Algorithms

| Component | Implementation | Time Complexity |
| :--- | :--- | :--- |
| Primary Storage (`ProductTree`) | Self-balancing AVL Tree (keyed by `product_id`) | `O(log n)` search, insert, delete |
| Name Index (`_name_index`, API) | Hash Map (`dict`) | `O(1)` average exact lookup |
| Catalog Retrieval | In-order Tree Traversal | `O(n)` sorted by ID |
| Brand / Model Search | Linear scan with manual string matching | `O(n)` |
| Price-Range Search | Linear (`n < 20`) / Cached Merge Sort + Binary Search | `O(log n + k)` on cache hit |
| Sort by Price | Manual Merge Sort (stable) | `O(n log n)` worst case |
| Sort by RAM / Storage | Manual Quick Sort | `O(n log n)` average |
| Recommendations (`k` items) | Min-Max Normalization + Centroid KNN (Euclidean) | `O(n * m + n log n)` (`m` = search hits) |

## Project Structure

```text
DS-Project/
├── main.py                      # CLI entry point, terminal UI, and activity logging
├── models/
│   └── product.py               # Product model and JSON serialization
├── data_structure/
│   ├── product_tree.py          # AVL tree, name index, and JSON load/save
│   ├── search.py                # Brand, model, and price-range search engine
│   └── sort.py                  # Manual Merge Sort and Quick Sort implementations
├── data_processing/
│   └── vectorizer.py            # Feature normalization, vectorization, and Euclidean distance
├── system/
│   └── recommender.py           # Centroid-based KNN recommendation engine
└── storage/
    └── products.json            # Sample mobile catalog dataset
```

## Getting Started

**Requirements:** Python 3.8+ (uses only the Python standard library; no third-party packages required).

```bash
git clone https://github.com/Mahdi3831/DS-Project.git
cd DS-Project
python3 main.py
```

On Windows, run `python main.py`. Sample data loads automatically from `storage/products.json`, and modifications can be saved on exit.

### CLI Preview

```text
============================================================
 StoreX Management System
============================================================

Total Products: 18
Session Activities: 0

Main Menu:
 1. Product Management
 2. View All Products
 3. Search Products
 4. Sort Products
 5. System Logs & Statistics
 6. Save & Exit
```

## Contributors

- **Mahshid Rajabi Rad** ([@mah05rad](https://github.com/mah05rad)) — Core AVL Tree (`product_tree.py`), Search Engine (`search.py`), Sorting Engine (`sort.py`), CLI integration, debugging, and documentation.
- **Mahdi FerdosiZadeh** ([@Mahdi3831](https://github.com/Mahdi3831)) — Product model (`product.py`), feature vectorization (`vectorizer.py`), KNN Recommender (`recommender.py`), CLI integration, debugging, and documentation.