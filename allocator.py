"""Booking logic for the College Bus Seat Allocator (no UI code here).

Same rules as the terminal version: first come first served, a waitlist when
a bus is full, and the first waitlisted student gets a seat that is cancelled.
Data is saved in bookings.json.
"""
import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bookings.json")

# route name -> number of seats
ROUTES = {"Route A - Main Gate": 12, "Route B - City Center": 8, "Route C - Railway Station": 16}


def load():
    data = {r: {"seats": {}, "waitlist": []} for r in ROUTES}
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            saved = json.load(f)
        for r in ROUTES:
            if r in saved:
                data[r] = saved[r]
    return data


def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def find_seat(data, route, student):
    for seat, name in data[route]["seats"].items():
        if name == student:
            return seat
    return None


def free_seats(data, route):
    taken = data[route]["seats"]
    return [str(n) for n in range(1, ROUTES[route] + 1) if str(n) not in taken]


def book(data, route, student, wanted=None):
    """Returns (kind, message); kind is success, warning or error."""
    student = student.strip().upper()
    if not student:
        return "error", "Please enter a student name or ID."
    info = data[route]
    if find_seat(data, route, student):
        return "error", f"{student} already has a seat on this route."
    if student in info["waitlist"]:
        return "error", f"{student} is already on the waitlist."

    free = free_seats(data, route)
    note = ""
    if free:
        seat = wanted if wanted in free else free[0]
        if wanted and wanted not in free:
            note = f" (seat {wanted} was taken)"
        info["seats"][seat] = student
        save(data)
        return "success", f"Booked! {student} gets seat {seat} on {route}.{note}"
    info["waitlist"].append(student)
    save(data)
    return "warning", f"Bus full. {student} is #{len(info['waitlist'])} on the waitlist."


def cancel(data, route, student):
    student = student.strip().upper()
    info = data[route]
    seat = find_seat(data, route, student)
    if seat:
        del info["seats"][seat]
        msg = f"Cancelled seat {seat} for {student}."
        if info["waitlist"]:
            nxt = info["waitlist"].pop(0)
            info["seats"][seat] = nxt
            msg += f" Waitlisted student {nxt} now gets seat {seat}."
        save(data)
        return "success", msg
    if student in info["waitlist"]:
        info["waitlist"].remove(student)
        save(data)
        return "success", f"{student} removed from the waitlist."
    return "error", "No booking found for that student."
