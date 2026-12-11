"""Đo thời gian và bộ nhớ đỉnh của summary_slow và summary_fast."""
import timeit
import tracemalloc

from bao_cao_ca import summary_fast, summary_slow


def make_trips(n):
    """Tạo n cuốc giống dữ liệu chạy thử trong bao_cao_ca.py."""
    trips = []
    for k in range(n):
        status = "CANCELLED" if k % 7 == 0 else "DONE"
        trips.append((f"BK{k}", status, 20000 + k % 5 * 1000))
    return trips


def do_time(func, trips, top):
    """Thời gian chạy trung bình (giây), đo bằng timeit."""
    return timeit.timeit(lambda: func(trips, top), number=1)


def do_memory(func, trips, top):
    """Bộ nhớ đỉnh (byte) mà func cấp phát thêm, đo bằng tracemalloc."""
    tracemalloc.start()
    func(trips, top)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def main():
    print("n\tthoi_gian_cham\tthoi_gian_nhanh\tbo_nho_dinh_cham\tbo_nho_dinh_nhanh")
    for n in (2000, 4000, 8000):
        trips = make_trips(n)
        t_slow = do_time(summary_slow, trips, 3)
        t_fast = do_time(summary_fast, trips, 3)
        m_slow = do_memory(summary_slow, trips, 3)
        m_fast = do_memory(summary_fast, trips, 3)
        print(f"{n}\t{t_slow:.6f}\t{t_fast:.6f}\t{m_slow}\t{m_fast}")


if __name__ == "__main__":
    main()
