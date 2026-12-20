"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: (list cặp đã ghép theo thứ tự ghép, list khách còn chờ theo thứ tự đặt)."""
    pairs = []
    waiting = []
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        for i in range(len(waiting)):
            old_route, old_customer = waiting[i]
            if old_route == route:
                if old_customer != customer:
                    pairs.append((old_customer, customer))
                    waiting.pop(i)
                break
        else:
            waiting.append((route, customer))
    return pairs, [customer for route, customer in waiting]


def match_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    pairs = []
    waiting = {}
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        old_customer = waiting.get(route)
        if old_customer is not None:
            if old_customer != customer:
                pairs.append((old_customer, customer))
                del waiting[route]
        else:
            waiting[route] = customer
    return pairs, list(waiting.values())


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối."""
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    lines.append("Còn chờ: " + (", ".join(waiting) if waiting else "không có"))
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
