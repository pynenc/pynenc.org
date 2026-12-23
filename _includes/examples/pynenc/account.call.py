from account import transfer

ana = [transfer("ana", 10), transfer("ana", 20)]
bob = transfer("bob", 30)

first, second = sorted(call.result for call in ana)
print("ana's transfers overlap:", second[0] < first[1])
print("bob waits for ana:      ", bob.result[0] > first[1])
