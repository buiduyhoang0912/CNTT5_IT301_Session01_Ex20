"""Báo cáo cuối ngày của sàn Shopee. Hàm daily_report là bản đang chạy; bạn viết daily_report_fast."""


def daily_report(orders):
    """Có sẵn: bản đang chạy. orders là list dict {"code", "buyer", "amount"}. Không sửa hàm này."""
    total = 0
    for o in orders:
        total += o["amount"]

    buyers = []
    for o in orders:
        if o["buyer"] not in buyers:
            buyers.append(o["buyer"])

    best_buyer, best_spent = None, -1
    for b in buyers:
        spent = 0
        for o in orders:
            if o["buyer"] == b:
                spent += o["amount"]
        if spent > best_spent:
            best_buyer, best_spent = b, spent

    big = []
    for o in orders:
        average = sum(x["amount"] for x in orders) / len(orders)
        if o["amount"] > 2 * average:
            big.append(o["code"])

    orders.sort(key=lambda o: o["amount"], reverse=True)
    return {"total": total, "buyers": len(buyers), "best_buyer": best_buyer,
            "big_orders": big, "largest": orders[0]["code"]}


def daily_report_fast(orders):
    """Bản bạn viết: cùng kết quả với daily_report, chạy 200.000 đơn trong 3 giây, không sửa orders (xem đề, mục 2)."""
    if not orders:
        return {"total": 0, "buyers": 0, "best_buyer": None, "big_orders": [], "largest": None}

    # 1. Tính tổng tiền và tìm đơn cao nhất trong 1 lượt -> O(n)
    # Dùng dấu > để giữ đơn đứng trước nếu bằng tiền nhau (bẫy 2)
    total = 0
    largest_code = orders[0]["code"]
    largest_amount = orders[0]["amount"]
    for order in orders:
        amount = order["amount"]
        total += amount
        if amount > largest_amount:
            largest_amount = amount
            largest_code = order["code"]

    # 2. Tính trung bình 1 lần rồi lọc các đơn lớn giữ nguyên thứ tự -> O(n)
    average = total / len(orders)
    threshold = 2 * average
    big_orders = [order["code"] for order in orders if order["amount"] > threshold]

    # 3. Gom khách bằng cách sắp xếp bản sao (buyer, vị trí đầu, amount) -> O(n log n), không dùng set/dict
    records = [(order["buyer"], idx, order["amount"]) for idx, order in enumerate(orders)]
    records.sort()

    buyer_count = 0
    best_buyer = None
    best_spent = -1
    best_first_idx = len(orders)

    current_buyer = records[0][0]
    group_first_idx = records[0][1]
    group_spent = records[0][2]

    # Duyệt 1 lượt trên records đã sắp xếp -> O(n)
    for buyer, idx, amount in records[1:]:
        if buyer == current_buyer:
            group_spent += amount
        else:
            buyer_count += 1
            if best_buyer is None or group_spent > best_spent or (
                group_spent == best_spent and group_first_idx < best_first_idx
            ):
                best_buyer = current_buyer
                best_spent = group_spent
                best_first_idx = group_first_idx
            current_buyer = buyer
            group_first_idx = idx
            group_spent = amount

    buyer_count += 1
    if best_buyer is None or group_spent > best_spent or (
        group_spent == best_spent and group_first_idx < best_first_idx
    ):
        best_buyer = current_buyer

    return {
        "total": total,
        "buyers": buyer_count,
        "best_buyer": best_buyer,
        "big_orders": big_orders,
        "largest": largest_code,
    }


if __name__ == "__main__":
    def sample():
        return [
            {"code": "DH01", "buyer": "an", "amount": 300000},
            {"code": "DH02", "buyer": "binh", "amount": 1500000},
            {"code": "DH03", "buyer": "an", "amount": 200000},
            {"code": "DH04", "buyer": "chi", "amount": 250000},
            {"code": "DH05", "buyer": "binh", "amount": 100000},
            {"code": "DH06", "buyer": "dung", "amount": 1600000},
            {"code": "DH07", "buyer": "an", "amount": 150000},
        ]
    orders = sample()
    print("Bản đang chạy:", daily_report(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    orders = sample()
    print("Bản của bạn:  ", daily_report_fast(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    print("Ngày chưa có đơn:", daily_report_fast([]))
