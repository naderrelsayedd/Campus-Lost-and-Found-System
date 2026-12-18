
from services.found_items_service import FoundItemsService
from services.missing_items_service import MissingItemsService
from services.claims_service import ClaimsService
from services.history_service import HistoryService
from services.reports_service import ReportsService


def print_header(title):
    print("\n" + "=" * 55)
    print(f"       {title}")
    print("=" * 55)


def pause():
    input("\nPress Enter to continue...")


def run_console():
    # Share a single FoundItemsService (BST) and HistoryService (LinkedList)
    # across all services so every menu stays synchronized in memory.
    history_service = HistoryService()
    found_service = FoundItemsService(history_service=history_service)
    missing_service = MissingItemsService(found_service=found_service)
    claims_service = ClaimsService(
        found_service=found_service,
        history_service=history_service
    )
    reports_service = ReportsService(found_service=found_service)

    while True:
        print_header("CAMPUS LOST AND FOUND SYSTEM")

        print("1. Found Items Management")
        print("2. Missing Items Management")
        print("3. Claims Management")
        print("4. Reports")
        print("5. Item History")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            found_items_menu(found_service)

        elif choice == "2":
            missing_items_menu(missing_service)

        elif choice == "3":
            claims_menu(claims_service)

        elif choice == "4":
            reports_menu(reports_service)

        elif choice == "5":
            history_menu(history_service)

        elif choice == "0":
            print("\nThank you for using the system!")
            break

        else:
            print("\nInvalid choice. Please try again.")
            pause()


def found_items_menu(service):
    while True:
        print_header("FOUND ITEMS MANAGEMENT")
        print("1. Add Found Item")
        print("2. View All Found Items")
        print("3. Search Item by ID (BST)")
        print("4. Search Stored Items (Category / Date / Location / Description)")
        print("5. Update Item Status")
        print("0. Back")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                name = input("Item name: ")
                description = input("Description: ")
                category = input("Category: ")
                date_found = input("Date found (YYYY-MM-DD): ")
                location_found = input("Location found: ")
                stored_by = input("Stored by (optional): ")

                item = service.add_item(
                    name, description, category,
                    date_found, location_found, stored_by or None
                )

                print("\nItem added successfully!")
                print(item)

            elif choice == "2":
                items = service.get_all_items()

                if not items:
                    print("\nNo found items available.")
                else:
                    for item in items:
                        print(item)

            elif choice == "3":
                item_id = int(input("Enter Item ID: "))
                item = service.search_item(item_id)

                if item:
                    print("\nItem found:")
                    print(item)
                    print(f"  Description: {item.description}")
                    print(f"  Date Found: {item.date_found}")
                    print(f"  Location: {item.location_found}")
                    print(f"  Stored By: {item.stored_by or '-'}")
                else:
                    print("\nItem not found.")

            elif choice == "4":
                print("\nLeave any filter blank to skip it.")
                category = input("Category: ").strip() or None
                date_found = input("Date found (YYYY-MM-DD): ").strip() or None
                location = input("Location found: ").strip() or None
                description = input("Description / name keyword: ").strip() or None

                results = service.search_stored_items(
                    category=category,
                    date_found=date_found,
                    location=location,
                    description=description,
                    status="STORED"
                )

                if not results:
                    print("\nNo matching stored items found.")
                else:
                    print(f"\nFound {len(results)} matching stored item(s):")
                    for item in results:
                        print(item)
                        print(
                            f"  Found: {item.date_found} | "
                            f"Location: {item.location_found} | "
                            f"Description: {item.description}"
                        )

            elif choice == "5":
                item_id = int(input("Enter Item ID: "))
                item = service.search_item(item_id)
                if item is None:
                    print("\nItem not found.")
                    pause()
                    continue

                allowed = service.get_allowed_transitions(item.status)
                if not allowed:
                    print(
                        f"\nItem #{item_id} is {item.status} and cannot "
                        f"be updated further."
                    )
                    pause()
                    continue

                options_text = " or ".join(allowed)
                print(
                    f"\nCurrent status: {item.status} "
                    f"(Note: items become CLAIMED only after claim verification.)"
                )
                new_status = input(
                    f"New status ({options_text}): "
                ).strip().upper()
                details = input("Details (optional): ")

                service.update_status(
                    item_id, new_status, details or None
                )
                print("\nItem status updated successfully!")

            elif choice == "0":
                break

            else:
                print("\nInvalid choice.")

        except Exception as error:
            print(f"\nError: {error}")

        pause()


def missing_items_menu(service):
    while True:
        print_header("MISSING ITEMS MANAGEMENT")
        print("1. Submit Missing Report")
        print("2. View All Missing Reports")
        print("3. Search Missing Reports")
        print("4. Find Possible Matches")
        print("0. Back")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                student_name = input("Student name: ")
                item_name = input("Missing item name: ")
                description = input("Description: ")
                category = input("Category: ")
                date_lost = input("Approximate date lost: ")
                location_lost = input("Last known location: ")

                report = service.add_report(
                    student_name, item_name, description,
                    category, date_lost, location_lost
                )

                print("\nMissing report submitted successfully!")
                print(report)

            elif choice == "2":
                reports = service.get_all_reports()

                if not reports:
                    print("\nNo missing reports available.")
                else:
                    for report in reports:
                        print(report)

            elif choice == "3":
                keyword = input("Enter search keyword: ")
                results = service.search_reports(keyword)

                if not results:
                    print("\nNo matching reports found.")
                else:
                    for report in results:
                        print(report)

            elif choice == "4":
                report_id = int(input("Enter Missing Report ID: "))
                matches = service.find_possible_matches(report_id)

                if not matches:
                    print("\nNo possible matches found.")
                else:
                    print("\nPossible matching found items:")
                    for item, score in matches:
                        print(f"\nMatch Score: {score}/10")
                        print(item)
                    

            elif choice == "0":
                break

            else:
                print("\nInvalid choice.")

        except Exception as error:
            print(f"\nError: {error}")

        pause()


def claims_menu(service):
    while True:
        print_header("CLAIMS MANAGEMENT")
        print("1. Submit a Claim")
        print("2. View All Pending Claims (FIFO Queue)")
        print("3. View Next Pending Claim")
        print("4. Process Next Claim (FIFO)")
        print("5. View Queue Size")
        print("0. Back")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                item_id = int(input("Found Item ID: "))
                student_name = input("Student name: ")
                details = input("Ownership identifying details: ")

                claim = service.submit_claim(
                    item_id, student_name, details
                )

                print("\nClaim submitted successfully!")
                print(claim)

            elif choice == "2":
                claims = service.get_pending_claims()

                if not claims:
                    print("\nThere are no pending claims.")
                else:
                    print("\nPending claims in FIFO order:")
                    for position, claim in enumerate(claims, start=1):
                        print(f"{position}. {claim}")
                        print(f"   Details: {claim.identifying_details}")

            elif choice == "3":
                claim = service.get_next_claim()

                if claim:
                    print("\nNext pending claim:")
                    print(claim)
                    print(f"   Details: {claim.identifying_details}")
                else:
                    print("\nThere are no pending claims.")

            elif choice == "4":
                if service.get_queue_size() == 0:
                    print("\nThere are no pending claims.")
                else:
                    next_claim = service.get_next_claim()
                    print("\nOldest pending claim:")
                    print(next_claim)
                    print(f"   Details: {next_claim.identifying_details}")

                    verified_input = input(
                        "Is ownership verified? (y/n): "
                    ).strip().lower()

                    if verified_input not in ("y", "n"):
                        print("\nInvalid answer.")
                        pause()
                        continue

                    verified = verified_input == "y"
                    verified_by = input("Verified by (staff name): ")

                    claim = service.process_next_claim(
                        verified, verified_by
                    )

                    print("\nClaim processed successfully!")
                    print(claim)
                    if verified:
                        print(
                            "Item status is now CLAIMED. Mark it RETURNED "
                            "in Found Items Management after handover."
                        )

            elif choice == "5":
                print(
                    "\nPending claims:",
                    service.get_queue_size()
                )

            elif choice == "0":
                break

            else:
                print("\nInvalid choice.")

        except Exception as error:
            print(f"\nError: {error}")

        pause()


def reports_menu(service):
    while True:
        print_header("REPORTS")
        print("1. View Unclaimed Items - STORED (by Date)")
        print("2. View Unclaimed Items - STORED (by Category)")
        print("3. View All Unresolved Items - STORED & CLAIMED (by Date)")
        print("4. View All Unresolved Items - STORED & CLAIMED (by Category)")
        print("5. View Items by Status")
        print("6. View Status Summary")
        print("0. Back")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                items = service.get_unresolved_items(
                    "date_found", include_claimed=False
                )

                print("\nUnclaimed Items (STORED) - Sorted by Date:")
                for item in items:
                    print(f"{item} | Date: {item.date_found}")

            elif choice == "2":
                items = service.get_unresolved_items(
                    "category", include_claimed=False
                )

                print("\nUnclaimed Items (STORED) - Sorted by Category:")
                for item in items:
                    print(f"{item} | Date: {item.date_found}")

            elif choice == "3":
                items = service.get_unresolved_items(
                    "date_found", include_claimed=True
                )

                print("\nUnresolved Items (STORED & CLAIMED) - Sorted by Date:")
                for item in items:
                    print(f"{item} | Date: {item.date_found}")

            elif choice == "4":
                items = service.get_unresolved_items(
                    "category", include_claimed=True
                )

                print("\nUnresolved Items (STORED & CLAIMED) - Sorted by Category:")
                for item in items:
                    print(f"{item} | Date: {item.date_found}")

            elif choice == "5":
                status = input(
                    "Enter status (STORED, CLAIMED, RETURNED, DISPOSED): "
                ).strip().upper()

                items = service.get_items_by_status(status)

                if not items:
                    print("\nNo items found with this status.")
                else:
                    for item in items:
                        print(item)

            elif choice == "6":
                summary = service.get_status_summary()

                print("\nSYSTEM STATUS SUMMARY")
                for status, count in summary.items():
                    print(f"{status}: {count}")

            elif choice == "0":
                break

            else:
                print("\nInvalid choice.")

        except Exception as error:
            print(f"\nError: {error}")

        pause()


def history_menu(service):
    while True:
        print_header("ITEM HISTORY")
        print("1. View History of an Item")
        print("2. View All History")
        print("3. Count Events for an Item")
        print("0. Back")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                item_id = int(input("Enter Item ID: "))
                events = service.get_item_history(item_id)

                if not events:
                    print("\nNo history found for this item.")
                else:
                    for event in events:
                        print(event)

            elif choice == "2":
                events = service.get_all_history()

                if not events:
                    print("\nNo history records available.")
                else:
                    for event in events:
                        print(event)

            elif choice == "3":
                item_id = int(input("Enter Item ID: "))
                count = service.get_history_count(item_id)
                print(f"\nNumber of history events: {count}")

            elif choice == "0":
                break

            else:
                print("\nInvalid choice.")

        except Exception as error:
            print(f"\nError: {error}")

        pause()
