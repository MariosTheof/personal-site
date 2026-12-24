#!/usr/bin/env python3
"""Measure the Earth by timing connections to Amazon's data centres.

Usage: python3 earth.py LATITUDE LONGITUDE
   eg: python3 earth.py 37.98 23.73
"""
import math
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor

C = 299_792.458          # speed of light in a vacuum, km/s
N = 1.468                # refractive index of ordinary fibre
V = C / N                # speed of light in fibre, km/s
TRIES = 12

# Approximate locations. Amazon only says which city or state each region is in.
REGIONS = {
    "us-east-1": ("Virginia", 39.0, -77.5),
    "us-east-2": ("Ohio", 40.0, -83.0),
    "us-west-1": ("N. California", 37.4, -122.0),
    "us-west-2": ("Oregon", 45.8, -119.7),
    "ca-central-1": ("Montreal", 45.5, -73.6),
    "ca-west-1": ("Calgary", 51.0, -114.1),
    "mx-central-1": ("Queretaro", 20.6, -100.4),
    "sa-east-1": ("Sao Paulo", -23.5, -46.6),
    "eu-central-1": ("Frankfurt", 50.1, 8.7),
    "eu-central-2": ("Zurich", 47.4, 8.5),
    "eu-west-1": ("Dublin", 53.3, -6.3),
    "eu-west-2": ("London", 51.5, -0.1),
    "eu-west-3": ("Paris", 48.9, 2.4),
    "eu-north-1": ("Stockholm", 59.3, 18.1),
    "eu-south-1": ("Milan", 45.5, 9.2),
    "eu-south-2": ("Zaragoza", 41.6, -0.9),
    "il-central-1": ("Tel Aviv", 32.1, 34.8),
    "me-central-1": ("UAE", 25.0, 55.1),
    "af-south-1": ("Cape Town", -33.9, 18.4),
    "ap-south-1": ("Mumbai", 19.1, 72.9),
    "ap-south-2": ("Hyderabad", 17.4, 78.5),
    "ap-southeast-1": ("Singapore", 1.35, 103.8),
    "ap-southeast-2": ("Sydney", -33.9, 151.2),
    "ap-southeast-3": ("Jakarta", -6.2, 106.8),
    "ap-southeast-4": ("Melbourne", -37.8, 145.0),
    "ap-east-1": ("Hong Kong", 22.3, 114.2),
    "ap-northeast-1": ("Tokyo", 35.7, 139.7),
    "ap-northeast-2": ("Seoul", 37.6, 127.0),
    "ap-northeast-3": ("Osaka", 34.7, 135.5),
}


def angle(lat1, lon1, lat2, lon2):
    """Angle between two places, seen from the centre of the Earth, in degrees."""
    p1, p2, dl = map(math.radians, (lat1, lat2, lon1 - lon2))
    return math.degrees(math.acos(
        math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)))


def fastest(region):
    """Shortest TCP handshake in TRIES attempts, in seconds."""
    host, best = f"dynamodb.{region}.amazonaws.com", None
    for _ in range(TRIES):
        try:
            ip = socket.gethostbyname(host)      # not timed
            start = time.perf_counter()
            socket.create_connection((ip, 443), timeout=2).close()
            took = time.perf_counter() - start
            best = took if best is None else min(best, took)
        except OSError:
            pass
        time.sleep(0.05)
    return region, best


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    lat, lon = float(sys.argv[1]), float(sys.argv[2])
    with ThreadPoolExecutor(12) as pool:
        times = [r for r in pool.map(fastest, REGIONS) if r[1]]
    rows = []
    for region, rtt in times:
        name, rlat, rlon = REGIONS[region]
        theta = angle(lat, lon, rlat, rlon)
        fibre = V * rtt / 2
        rows.append((fibre * 360 / theta, name, rtt * 1000, theta, fibre))
    print(f"{'':14}{'round trip':>11}{'angle':>9}{'fibre at most':>15}{'Earth at most':>15}")
    for earth, name, ms, theta, fibre in sorted(rows):
        print(f"{name:14}{ms:8.1f} ms{theta:8.1f}°{fibre:12,.0f} km{earth:12,.0f} km")


if __name__ == "__main__":
    main()
