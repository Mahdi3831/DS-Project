from system.store import Store
from models.product import Product


def print_menu():
    print("\n===== Mobile Store System =====")
    print("1. Add product")
    print("2. List products")
    print("3. Edit product")
    print("4. Remove product")
    print("5. Exit")


def add_product_flow(store: Store):
    try:
        product_id = int(input("Product ID: "))
        brand = input("Brand: ")
        model = input("Model: ")
        color = input("Color: ")
        weight = float(input("Weight (grams): "))
        processor = input("Processor: ")
        camera = input("Camera: ")
        ram = int(input("RAM (GB): "))
        storage = int(input("Storage (GB): "))
        battery = int(input("Battery (mAh): "))
        price = int(input("Price: "))

        product = Product(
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

        store.add_product(product)
        print("✅ Product added successfully.")

    except ValueError:
        print("❌ Invalid input.")
    except Exception as e:
        print(f"❌ Error: {e}")


def list_products_flow(store: Store):
    products = store.get_all_products()

    if not products:
        print("📭 No products available.")
        return

    print("\n📱 Product List:")
    for product in products:
        print(product)


def edit_product_flow(store: Store):
    try:
        product_id = int(input("Enter Product ID to edit: "))
        product = store.get_product_by_id(product_id)

        if product is None:
            print("❌ Product not found.")
            return

        print("\nLeave input empty to keep current value.")

        brand = input(f"Brand [{product.brand}]: ") or product.brand
        model = input(f"Model [{product.model}]: ") or product.model
        color = input(f"Color [{product.color}]: ") or product.color

        weight_in = input(f"Weight [{product.weight}]: ")
        weight = float(weight_in) if weight_in else product.weight

        processor = input(f"Processor [{product.processor}]: ") or product.processor
        camera = input(f"Camera [{product.camera}]: ") or product.camera

        ram_in = input(f"RAM [{product.ram}]: ")
        ram = int(ram_in) if ram_in else product.ram

        storage_in = input(f"Storage [{product.storage}]: ")
        storage = int(storage_in) if storage_in else product.storage

        battery_in = input(f"Battery [{product.battery}]: ")
        battery = int(battery_in) if battery_in else product.battery

        price_in = input(f"Price [{product.price}]: ")
        price = int(price_in) if price_in else product.price

        updated_product = Product(
            product_id=product.product_id,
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

        updated_product.rating = product.rating
        updated_product.sold_count = product.sold_count

        store.update_product(updated_product)
        print("✅ Product updated successfully.")

    except ValueError:
        print("❌ Invalid input.")
    except Exception as e:
        print(f"❌ Error: {e}")


def remove_product_flow(store: Store):
    try:
        product_id = int(input("Enter Product ID to remove: "))
        store.remove_product(product_id)
        print("🗑️ Product removed successfully.")
    except ValueError:
        print("❌ Invalid ID.")
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    store = Store()

    while True:
        print_menu()
        choice = input("Select an option: ").strip()

        if choice == "1":
            add_product_flow(store)
        elif choice == "2":
            list_products_flow(store)
        elif choice == "3":
            edit_product_flow(store)
        elif choice == "4":
            remove_product_flow(store)
        elif choice == "5":
            store.save()
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice.")


if __name__ == "__main__":
    main()
