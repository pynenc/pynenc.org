from shop import ship_order

order = ship_order("order-1")  # returns at once, a worker runs it
print(order.result(timeout=30))
