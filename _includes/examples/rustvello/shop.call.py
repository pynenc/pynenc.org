from shop import ship_order

# returns at once, a worker runs it
order = ship_order("order-1")
print(order.result(timeout=30))
