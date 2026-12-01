"""Nghiên cứu mở rộng: dùng cProfile đo hiệu năng hàm daily_report với 3.000 đơn."""

import random
from bao_cao_ngay import daily_report


def build_orders(n):
    rng = random.Random(42)
    return [
        {"code": f"DH{i}", "buyer": f"k{rng.randint(1, 1000)}", "amount": rng.randint(1, 200) * 1000}
        for i in range(n)
    ]


if __name__ == "__main__":
    orders = build_orders(3000)
    daily_report(orders)
