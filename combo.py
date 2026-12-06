"""Nghiệp vụ gợi ý combo trong ngân sách cho quán Cơm Tấm Phúc Lộc Thọ trên GrabFood.

Thực đơn là list các món [mã món, tên món, giá (đồng)]. Một combo là một tập các món khác nhau (mỗi món nhiều nhất một phần),
không rỗng, tổng giá không vượt ngân sách. Các hàm liệt kê, đếm combo viết bằng ĐỆ QUY.
"""
import timeit

SAMPLE_MENU = [
    ["CT01", "Cơm tấm sườn", 55000], ["CT02", "Cơm tấm sườn bì chả", 69000], ["CT03", "Canh khổ qua", 25000],
    ["CT04", "Trà đá", 5000], ["CT05", "Chả trứng thêm", 15000], ["CT06", "Nước sâm", 18000], ["CT07", "Sườn thêm", 30000],
]


def make_menu():
    """Có sẵn. Trả về bản sao thực đơn mẫu."""
    return [m[:] for m in SAMPLE_MENU]


def make_big_prices(n):
    """Có sẵn. Giá n món giả lập (đồng)."""
    return [5000 + (k * 7919) % 60 * 1000 for k in range(n)]


def money(amount):
    """Có sẵn. 99000 -> "99.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_budget(text):
    """Có sẵn. Ngân sách là số nguyên từ 10.000 đến 2.000.000; sai báo ValueError."""
    text = text.strip()
    if not text.isdigit() or not 10000 <= int(text) <= 2000000:
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    return int(text)


def count_combos_v1(prices, budget):
    """Giải pháp 1. Số combo (tập món không rỗng) có tổng giá <= budget; prices là list giá. Không làm đổi prices."""
    if budget < 0 or not prices:
        return 0

    def count_from(i, total):
        # Trường hợp cơ sở: đã xét hết tất cả các món
        if i == len(prices):
            return 1 if total <= budget else 0
        # Rẽ đủ 2 nhánh: không chọn món i và chọn món i
        return count_from(i + 1, total) + count_from(i + 1, total + prices[i])

    # Trừ 1 để bỏ tập rỗng
    return count_from(0, 0) - 1


def count_combos_v2(prices, budget):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt khi ngân sách nhỏ so với thực đơn;
    40 món, ngân sách 200.000đ trong 1 giây. Không làm đổi prices."""
    if budget < 0 or not prices:
        return 0
    # Sắp xếp giá tăng dần trên bản sao để cắt tỉa, không đổi list gốc
    sorted_prices = sorted(prices)
    n = len(sorted_prices)
    suffix_sums = [0] * (n + 1)
    for idx in range(n - 1, -1, -1):
        suffix_sums[idx] = suffix_sums[idx + 1] + sorted_prices[idx]

    def count_from(i, remaining):
        # Cắt nhánh 1: hết món hoặc món rẻ nhất còn lại đã vượt ngân sách còn lại
        if i == n or sorted_prices[i] > remaining:
            return 1
        # Cắt nhánh 2: đủ tiền mua hết mọi món còn lại thì mọi tập con đều hợp lệ
        if remaining >= suffix_sums[i]:
            return 1 << (n - i)
        return count_from(i + 1, remaining) + count_from(i + 1, remaining - sorted_prices[i])

    # Trừ 1 để bỏ tập rỗng
    return count_from(0, budget) - 1


def best_combo(menu, budget):
    """Combo có tổng giá lớn nhất không vượt budget; nhiều combo cùng tổng thì chọn combo ít món hơn,
    vẫn bằng thì chọn combo có món đứng trước trong thực đơn (so lần lượt chỉ số món). Trả về list món theo thứ tự thực đơn,
    hoặc [] nếu không món nào vừa ngân sách. Đệ quy."""
    best_total = 0
    best_indices = []

    def is_better(total, indices):
        if not best_indices:
            return True
        if total != best_total:
            return total > best_total
        if len(indices) != len(best_indices):
            return len(indices) < len(best_indices)
        return indices < best_indices

    def search(i, total, chosen):
        nonlocal best_total, best_indices
        if i == len(menu):
            if chosen and is_better(total, chosen):
                best_total = total
                best_indices = chosen[:]
            return
        # Nhánh chọn món i khi tổng không vượt ngân sách
        price = menu[i][2]
        if total + price <= budget:
            chosen.append(i)
            search(i + 1, total + price, chosen)
            chosen.pop()
        # Nhánh không chọn món i
        search(i + 1, total, chosen)

    search(0, 0, [])
    return [menu[idx] for idx in best_indices]


def benchmark(sizes, budget=150000, number=1):
    """Với từng n trong sizes, trên make_big_prices(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        prices = make_big_prices(n)
        v1_ms = timeit.timeit(lambda: count_combos_v1(prices, budget), number=number) * 1000 / number
        v2_ms = timeit.timeit(lambda: count_combos_v2(prices, budget), number=number) * 1000 / number
        rows.append((n, v1_ms, v2_ms))
    return rows
