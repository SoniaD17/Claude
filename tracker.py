"""
Job Application Tracker
A simple CLI app to track your job applications.
"""

import csv
import json
import os
from datetime import date

DATA_FILE = "applications.json"
CSV_FILE = "applications.csv"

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

    deadline = input("Follow-up deadline (YYYY-MM-DD, or press Enter to skip): ").strip()
    if deadline:
        try:
            date.fromisoformat(deadline)
        except ValueError:
            print("Invalid date format. Skipping deadline.")
            deadline = ""

    app = {
        "id": max((a["id"] for a in applications), default=0) + 1,
        "company": company,
        "role": role,
        "status": "Applied",
        "date_applied": str(date.today()),
        "deadline": deadline,
        "notes": input("Notes (optional): ").strip(),
    }
    applications.append(app)
    save_data(applications)
    print(f"\nAdded: {role} at {company} (ID: {app['id']})")


def list_applications(applications, filtered=None):
    data = filtered if filtered is not None else applications
    if not data:
        print("\nNo applications found.")
        return

    print(
        f"\n{'ID':<5} {'Company':<20} {'Role':<22} {'Status':<12} "
        f"{'Applied':<12} {'Deadline':<12} {'Notes'}"
    )
    print("-" * 95)
    today = date.today()
    for app in data:
        deadline = app.get("deadline", "")
        # Flag overdue deadlines
        flag = ""
        if deadline:
            try:
                if date.fromisoformat(deadline) < today:
                    flag = " (!)"
            except ValueError:
                pass
        print(
            f"{app['id']:<5} {app['company']:<20} {app['role']:<22} "
            f"{app['status']:<12} {app['date_applied']:<12} "
            f"{(deadline + flag):<12} {app.get('notes', '')}"
        )
    print(f"\nTotal: {len(data)} application(s)")


def filter_by_status(applications):
    print("\nFilter by status:")
    for i, s in enumerate(STATUSES, 1):
        print(f"  {i}. {s}")
    print(f"  {len(STATUSES) + 1}. Show all")

    try:
        choice = int(input("Choose: ")) - 1
    except ValueError:
        print("Invalid input.")
        return

    if choice == len(STATUSES):
        list_applications(applications)
    elif 0 <= choice < len(STATUSES):
        filtered = [a for a in applications if a["status"] == STATUSES[choice]]
        print(f"\n--- {STATUSES[choice]} ({len(filtered)}) ---")
        list_applications(applications, filtered=filtered)
    else:
        print("Invalid choice.")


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
            deadline = input("Update follow-up deadline (YYYY-MM-DD, or press Enter to skip): ").strip()
            if deadline:
                try:
                    date.fromisoformat(deadline)
                    app["deadline"] = deadline
                except ValueError:
                    print("Invalid date format. Deadline not updated.")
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


def export_csv(applications):
    if not applications:
        print("\nNo data to export.")
        return

    fields = ["id", "company", "role", "status", "date_applied", "deadline", "notes"]
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for app in applications:
            row = {field: app.get(field, "") for field in fields}
            writer.writerow(row)

    print(f"\nExported {len(applications)} application(s) to '{CSV_FILE}'")
    print(f"Open it in Excel, Google Sheets, or any spreadsheet app.")


def show_summary(applications):
    if not applications:
        print("\nNo data yet.")
        return

    counts = {s: 0 for s in STATUSES}
    for app in applications:
        counts[app["status"]] = counts.get(app["status"], 0) + 1

    today = date.today()
    upcoming = [
        a for a in applications
        if a.get("deadline") and date.fromisoformat(a["deadline"]) >= today
    ]
    overdue = [
        a for a in applications
        if a.get("deadline") and date.fromisoformat(a["deadline"]) < today
        and a["status"] not in ("Offer", "Rejected", "Withdrawn")
    ]

    print("\n--- Summary ---")
    for status, count in counts.items():
        bar = "#" * count
        print(f"  {status:<12} {bar} ({count})")

    if overdue:
        print(f"\n  Overdue follow-ups: {len(overdue)}")
        for a in overdue:
            print(f"    - {a['role']} at {a['company']} (deadline: {a['deadline']})")

    if upcoming:
        print(f"\n  Upcoming deadlines: {len(upcoming)}")
        for a in sorted(upcoming, key=lambda x: x["deadline"]):
            print(f"    - {a['role']} at {a['company']} (deadline: {a['deadline']})")


def main():
    print("=" * 40)
    print("   Job Application Tracker")
    print("=" * 40)

    while True:
        print("\nWhat would you like to do?")
        print("  1. Add application")
        print("  2. List all applications")
        print("  3. Filter by status")
        print("  4. Update status")
        print("  5. Delete application")
        print("  6. Export to CSV")
        print("  7. Summary")
        print("  8. Quit")

        choice = input("\nChoice (1-8): ").strip()

        applications = load_data()

        if choice == "1":
            add_application(applications)
        elif choice == "2":
            list_applications(applications)
        elif choice == "3":
            filter_by_status(applications)
        elif choice == "4":
            update_status(applications)
        elif choice == "5":
            delete_application(applications)
        elif choice == "6":
            export_csv(applications)
        elif choice == "7":
            show_summary(applications)
        elif choice == "8":
            print("Good luck with your job search!")
            break
        else:
            print("Invalid choice. Enter 1-8.")


if __name__ == "__main__":
    main()
