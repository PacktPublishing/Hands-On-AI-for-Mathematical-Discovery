"""What a constant recognizer makes of the constants of 2023."""

import mpmath as mp

BASIS = ["pi", "log(2)", "log(3)"]
for x in (1.5703, 0.5468, 0.17257, 0.72004):
    print(f"{x:8}  {mp.identify(x, BASIS, tol=1e-3)}")
