"""Run `mypy typecheck_demo.py`: Repository[T] stops a Supplier going into a Product repository."""
from inventory_manager import Product, Repository, Supplier

products: Repository[Product] = Repository(lambda p: p.sku)
products.add(Product("SKU1", "Cable", "Accessories", 5))   # OK
products.add(Supplier("S1", "TechSource", "Chennai"))      # mypy error: wrong type
item = products.get("SKU1")
print(item.name.upper())                                   # OK: mypy knows item is a Product
