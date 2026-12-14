"""Smart Elevator Scheduler Simulator.

Simulates FCFS and SCAN (elevator algorithm) scheduling for one lift and
compares waiting time, travel distance and estimated energy use.
Pure standard library.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Request:
    passenger: str
    pickup: int
    drop: int
    arrival_time: int      # seconds

    @property
    def direction(self) -> int:
        return 1 if self.drop > self.pickup else -1


@dataclass
class Result:
    algorithm: str
    total_wait: int
    max_wait: int
    floors_travelled: int
    finish_time: int

    @property
    def avg_wait(self) -> float:
        return self.total_wait / max(1, self.passengers)

    passengers: int = 0

    @property
    def energy_kwh(self) -> float:
        return round(self.floors_travelled * 0.08, 2)  # rough per-floor estimate


SECONDS_PER_FLOOR = 3
DOOR_SECONDS = 5


def simulate(requests: list[Request], order: list[Request], algorithm: str,
             start_floor: int = 0) -> Result:
    """Serve requests in the given order, one passenger trip at a time."""
    floor, clock = start_floor, 0
    total_wait = max_wait = travelled = 0
    for req in order:
        clock = max(clock, req.arrival_time)
        to_pickup = abs(req.pickup - floor)
        travelled += to_pickup
        clock += to_pickup * SECONDS_PER_FLOOR
        wait = clock - req.arrival_time
        total_wait += wait
        max_wait = max(max_wait, wait)
        trip = abs(req.drop - req.pickup)
        travelled += trip
        clock += DOOR_SECONDS + trip * SECONDS_PER_FLOOR + DOOR_SECONDS
        floor = req.drop
    return Result(algorithm, total_wait, max_wait, travelled, clock, len(requests))


def fcfs_order(requests: list[Request]) -> list[Request]:
    return sorted(requests, key=lambda r: r.arrival_time)


def scan_order(requests: list[Request], start_floor: int = 0) -> list[Request]:
    """SCAN: sweep up serving pickups in floor order, then sweep down."""
    up = sorted((r for r in requests if r.pickup >= start_floor), key=lambda r: r.pickup)
    down = sorted((r for r in requests if r.pickup < start_floor),
                  key=lambda r: r.pickup, reverse=True)
    return up + down


def nearest_order(requests: list[Request], start_floor: int = 0) -> list[Request]:
    """Greedy nearest-pickup (SSTF-style) order."""
    remaining, order, floor = list(requests), [], start_floor
    while remaining:
        nxt = min(remaining, key=lambda r: abs(r.pickup - floor))
        order.append(nxt)
        floor = nxt.drop
        remaining.remove(nxt)
    return order


def main() -> None:
    requests = [
        Request("Asha", 0, 8, 0),
        Request("Rohan", 3, 10, 5),
        Request("Meera", 9, 1, 10),
        Request("Kabir", 2, 6, 15),
        Request("Isha", 7, 0, 20),
        Request("Dev", 1, 12, 25),
        Request("Sara", 11, 4, 30),
        Request("Arjun", 5, 9, 35),
    ]
    print("=== Smart Elevator Scheduler Simulator ===")
    print(f"Building: 12 floors | Passengers: {len(requests)} | Lift starts at floor 0\n")
    for r in requests:
        arrow = "up" if r.direction > 0 else "down"
        print(f"  t={r.arrival_time:>2}s  {r.passenger:<6} floor {r.pickup:>2} -> {r.drop:>2} ({arrow})")

    results = [
        simulate(requests, fcfs_order(requests), "FCFS"),
        simulate(requests, scan_order(requests), "SCAN"),
        simulate(requests, nearest_order(requests), "Nearest (SSTF)"),
    ]
    print(f"\n{'Algorithm':<16}{'Avg wait':>10}{'Max wait':>10}{'Floors':>8}{'Energy':>10}{'Finish':>9}")
    for res in results:
        print(f"{res.algorithm:<16}{res.avg_wait:>9.1f}s{res.max_wait:>9}s"
              f"{res.floors_travelled:>8}{res.energy_kwh:>8}kWh{res.finish_time:>8}s")
    best = min(results, key=lambda r: r.avg_wait)
    print(f"\nWinner on average wait: {best.algorithm} ({best.avg_wait:.1f}s per passenger).")


if __name__ == "__main__":
    main()
