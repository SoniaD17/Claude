"""
Job Application Tracker
A simple CLI app to track your job applications.
"""

import json
import os
from datetime import date

DATA_FILE = "applications.json"

STATUSES = ["Applied", "Interview", "Offer", "Rejected", "Withdrawn"]


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(applications):
    with open(DATA_FILE, "w") as f:
        json.dump(applications, f, indent=2)


def add_application(applications):
    print("\n--- Add New Application ---")
    company = input("Company name: ").strip()
    role = input("Job title/role: ").strip()
    if not company or not role:
        print("Company and role are required.")
        return

    app = {
        "id": max((a["id"] for a in applications), default=0) + 1,
        "company": company,
        "role": role,
        "status": "Applied",
        "date_applied": str(date.today()),
        "notes": input("Notes (optional): ").strip(),
    }
    applications.append(app)
    save_data(applications)
    print(f"\nAdded: {role} at {company} (ID: {app['id']})")


def list_applications(applications):
    if not applications:
        print("\nNo applications yet. Use 'Add' to get started!")
        return

    print(f"\n{'ID':<5} {'Company':<20} {'Role':<25} {'Status':<12} {'Date':<12}")
    print("-" * 76)
    for app in applications:
        print(
            f"{app['id']:<5} {app['company']:<20} {app['role']:<25} "
            f"{app['status']:<12} {app['date_applied']:<12}"
        )
    print(f"\nTotal: {len(applications)} application(s)")


def update_status(applications):
    list_applications(applications)
    if not applications:
        return

    try:
        app_id = int(input("\nEnter ID to update: "))
    except ValueError:
        print("Invalid ID.")
        return

    app = next((a for a in applications if a["id"] == app_id), None)
    if not app:
        print("Application not found.")
        return

    print(f"\nCurrent status: {app['status']}")
    print("Available statuses:")
    for i, s in enumerate(STATUSES, 1):
        print(f"  {i}. {s}")

    try:
        choice = int(input("Choose new status (number): ")) - 1
        if 0 <= choice < len(STATUSES):
            app["status"] = STATUSES[choice]
            notes = input("Add a note (press Enter to skip): ").strip()
            if notes:
                app["notes"] = notes
            save_data(applications)
            print(f"Updated to: {app['status']}")
        else:
            print("Invalid choice.")
    except ValueError:
        print("Invalid input.")


def delete_application(applications):
    list_applications(applications)
    if not applications:
        return

    try:
        app_id = int(input("\nEnter ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return

    app = next((a for a in applications if a["id"] == app_id), None)
    if not app:
        print("Application not found.")
        return

    confirm = input(f"Delete '{app['role']}' at '{app['company']}'? (y/n): ").lower()
    if confirm == "y":
        applications.remove(app)
        save_data(applications)
        print("Deleted.")


def show_summary(applications):
    if not applications:
        print("\nNo data yet.")
        return

    counts = {s: 0 for s in STATUSES}
    for app in applications:
        counts[app["status"]] = counts.get(app["status"], 0) + 1

    print("\n--- Summary ---")
    for status, count in counts.items():
        bar = "#" * count
        print(f"  {status:<12} {bar} ({count})")


def main():
    print("=" * 40)
    print("   Job Application Tracker")
    print("=" * 40)

    while True:
        print("\nWhat would you like to do?")
        print("  1. Add application")
        print("  2. List all applications")
        print("  3. Update status")
        print("  4. Delete application")
        print("  5. Summary")
        print("  6. Quit")

        choice = input("\nChoice (1-6): ").strip()

        applications = load_data()

        if choice == "1":
            add_application(applications)
        elif choice == "2":
            list_applications(applications)
        elif choice == "3":
            update_status(applications)
        elif choice == "4":
            delete_application(applications)
        elif choice == "5":
            show_summary(applications)
        elif choice == "6":
            print("Good luck with your job search!")
            break
        else:
            print("Invalid choice. Enter 1-6.")


if __name__ == "__main__":
    main()
