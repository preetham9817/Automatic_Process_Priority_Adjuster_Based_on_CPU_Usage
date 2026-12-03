import time

end = time.time() + 180

while time.time() < end:
    sum(i * i for i in range(100000))
