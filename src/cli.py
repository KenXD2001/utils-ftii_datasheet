import argparse
import os
import sys

from psycopg2 import OperationalError

from .config import load_database_config
from .csv_writer import write_csv
from .db import (
    build_create_table_statement,
    connect,
    fetch_applied_rejected_candidates,
    fetch_applied_verified_candidates,
    fetch_city_course_summary,
    fetch_city_preference_candidates,
    fetch_final_master_data_candidates,
    fetch_master_data_candidates,
    list_public_tables,
    verify_city_course_data,
)
from .schema_writer import write_schema

DEFAULT_OUTPUT_PATH = "output/database_schema.sql"
DEFAULT_VERIFIED_OUTPUT_PATH = "output/applied_verified_candidates.csv"
DEFAULT_REJECTED_OUTPUT_PATH = "output/applied_rejected_candidates.csv"
DEFAULT_CITY_PREFERENCE_OUTPUT_PATH = "output/city_preference_candidates.csv"
DEFAULT_MASTER_DATA_OUTPUT_PATH = "output/master_data_candidates.csv"
DEFAULT_FINAL_MASTER_DATA_OUTPUT_PATH = "output/final_master_data.csv"
DEFAULT_CITY_COURSE_SUMMARY_OUTPUT_PATH = "output/summary_city_course.csv"


def pull_database_schema(output_path: str = DEFAULT_OUTPUT_PATH) -> None:
    config = load_database_config()

    try:
        conn = connect(config)
    except OperationalError as exc:
        print("\nUnable to connect to the database.")
        print("Please verify your database settings in .env or environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD")
        print(f"\nError: {exc}")
        return

    try:
        tables = list_public_tables(conn)
        if not tables:
            print("No tables found in public schema.")
            return

        statements = [build_create_table_statement(conn, table_name) for table_name in tables]
        write_schema(statements, output_path)
        print(f"Database schema successfully written to: {output_path}")
    finally:
        conn.close()


def fetch_verified_candidates_csv(output_path: str = DEFAULT_VERIFIED_OUTPUT_PATH) -> None:
    config = load_database_config()

    try:
        conn = connect(config)
    except OperationalError as exc:
        print("\nUnable to connect to the database.")
        print("Please verify your database settings in .env or environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DATABASE_URL")
        print(f"\nError: {exc}")
        return

    try:
        rows = fetch_applied_verified_candidates(conn)
        if not rows:
            print("No applied/verified candidates found.")
            return

        headers = [
            "Application ID",
            "Name",
            "Email",
            "Mobile",
            "Registered Date",
            "Payment Upload Date",
            "Reference ID",
            "DUP ID",
            "Current Status",
            "Payment Status",
        ]

        formatted_rows = [
            {
                "Application ID": row["application_id"],
                "Name": row["name"],
                "Email": row["email"],
                "Mobile": row["mobile"],
                "Registered Date": row["registered_date"],
                "Payment Upload Date": row["payment_upload_date"],
                "Reference ID": row["reference_id"],
                "DUP ID": row["dup_id"],
                "Current Status": row["current_status"],
                "Payment Status": row["payment_status"],
            }
            for row in rows
        ]

        write_csv(formatted_rows, output_path, headers)
        print(f"Applied verified candidates CSV generated at: {output_path}")
    finally:
        conn.close()


def fetch_rejected_candidates_csv(output_path: str = DEFAULT_REJECTED_OUTPUT_PATH) -> None:
    config = load_database_config()

    try:
        conn = connect(config)
    except OperationalError as exc:
        print("\nUnable to connect to the database.")
        print("Please verify your database settings in .env or environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DATABASE_URL")
        print(f"\nError: {exc}")
        return

    try:
        rows = fetch_applied_rejected_candidates(conn)
        if not rows:
            print("No applied/rejected candidates found.")
            return

        headers = [
            "Application ID",
            "Name",
            "Email",
            "Mobile",
            "Registered Date",
            "Payment Upload Date",
            "Reference ID",
            "DUP ID",
            "Current Status",
            "Payment Status",
            "Reject Remarks",
        ]

        formatted_rows = [
            {
                "Application ID": row["application_id"],
                "Name": row["name"],
                "Email": row["email"],
                "Mobile": row["mobile"],
                "Registered Date": row["registered_date"],
                "Payment Upload Date": row["payment_upload_date"],
                "Reference ID": row["reference_id"],
                "DUP ID": row["dup_id"],
                "Current Status": row["current_status"],
                "Payment Status": row["payment_status"],
                "Reject Remarks": row.get("reject_remarks", ""),
            }
            for row in rows
        ]

        write_csv(formatted_rows, output_path, headers)
        print(f"Applied rejected candidates CSV generated at: {output_path}")
    finally:
        conn.close()


def fetch_city_preference_candidates_csv(output_path: str = DEFAULT_CITY_PREFERENCE_OUTPUT_PATH) -> None:
    config = load_database_config()

    try:
        conn = connect(config)
    except OperationalError as exc:
        print("\nUnable to connect to the database.")
        print("Please verify your database settings in .env or environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DATABASE_URL")
        print(f"\nError: {exc}")
        return

    try:
        rows = fetch_city_preference_candidates(conn)
        if not rows:
            print("No city preference candidates found.")
            return

        headers = [
            "Reference ID",
            "DUP ID",
            "Name",
            "Email",
            "Mobile",
            "City Preference",
        ]

        formatted_rows = [
            {
                "Reference ID": row["reference_id"],
                "DUP ID": row["dup_id"],
                "Name": row["name"],
                "Email": row["email"],
                "Mobile": row["mobile"],
                "City Preference": row["city_preference"],
            }
            for row in rows
        ]

        write_csv(formatted_rows, output_path, headers)
        print(f"City preference candidates CSV generated at: {output_path}")
    finally:
        conn.close()


def fetch_master_data_candidates_csv(output_path: str = DEFAULT_MASTER_DATA_OUTPUT_PATH) -> None:
    config = load_database_config()

    try:
        conn = connect(config)
    except OperationalError as exc:
        print("\nUnable to connect to the database.")
        print("Please verify your database settings in .env or environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DATABASE_URL")
        print(f"\nError: {exc}")
        return

    try:
        rows = fetch_master_data_candidates(conn)
        if not rows:
            print("No master data candidates found.")
            return

        headers = [
            "Application ID",
            "Name",
            "Email",
            "Mobile",
            "Reference ID",
            "DUP ID",
            "Course/Program One",
            "Course/Program Two",
            "First City Preference",
            "Second City Preference",
            "Third City Preference",
        ]

        formatted_rows = [
            {
                "Application ID": row["application_id"],
                "Name": row["name"],
                "Email": row["email"],
                "Mobile": row["mobile"],
                "Reference ID": row["reference_id"],
                "DUP ID": row["dup_id"],
                "Course/Program One": row["course_program_one"],
                "Course/Program Two": row["course_program_two"],
                "First City Preference": row["first_city_preference"],
                "Second City Preference": row["second_city_preference"],
                "Third City Preference": row["third_city_preference"],
            }
            for row in rows
        ]

        write_csv(formatted_rows, output_path, headers)
        print(f"Master data candidates CSV generated at: {output_path}")
    finally:
        conn.close()


def generate_final_master_data_csv(output_path: str = DEFAULT_FINAL_MASTER_DATA_OUTPUT_PATH) -> None:
    config = load_database_config()

    try:
        conn = connect(config)
    except OperationalError as exc:
        print("\nUnable to connect to the database.")
        print("Please verify your database settings in .env or environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DATABASE_URL")
        print(f"\nError: {exc}")
        return

    try:
        rows = fetch_final_master_data_candidates(conn)
        if not rows:
            print("No final master data candidates found.")
            return

        headers = list(rows[0].keys())
        write_csv(rows, output_path, headers)
        print(f"Final master data CSV generated at: {output_path}")
    finally:
        conn.close()


def fetch_city_course_summary_csv(output_path: str = DEFAULT_CITY_COURSE_SUMMARY_OUTPUT_PATH) -> None:
    config = load_database_config()

    try:
        conn = connect(config)
    except OperationalError as exc:
        print("\nUnable to connect to the database.")
        print("Please verify your database settings in .env or environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DATABASE_URL")
        print(f"\nError: {exc}")
        return

    try:
        rows = fetch_city_course_summary(conn)
        if not rows:
            print("No city course summary data found.")
            return

        headers = [
            "City Name",
            "First Preference",
            "Second Preference",
            "Third Preference",
            "Course Name",
            "Applied Count",
        ]

        formatted_rows = [
            {
                "City Name": row["City Name"],
                "First Preference": row["First Preference"],
                "Second Preference": row["Second Preference"],
                "Third Preference": row["Third Preference"],
                "Course Name": row["Course Name"],
                "Applied Count": row["Applied Count"],
            }
            for row in rows
        ]

        write_csv(formatted_rows, output_path, headers)
        print(f"City course summary generated at: {output_path}")
        
        # Perform data verification
        print("\n=== Data Verification Results ===")
        verification = verify_city_course_data(conn)
        
        print(f"Total candidates (submitted + verified): {verification['total_candidates']}")
        
        city_prefs = verification['city_preferences']
        print(f"City preferences breakdown:")
        print(f"  First preferences total: {city_prefs['first_total']}")
        print(f"  Second preferences total: {city_prefs['second_total']}")
        print(f"  Third preferences total: {city_prefs['third_total']}")
        print(f"  Sum of all preferences: {city_prefs['first_total'] + city_prefs['second_total'] + city_prefs['third_total']}")
        
        print(f"Course applications total: {verification['course_applications']}")
        
        # Cross-validation checks
        city_rows = [row for row in formatted_rows if row['City Name'] is not None]
        course_rows = [row for row in formatted_rows if row['Course Name'] is not None]
        
        city_first_sum = sum(row['First Preference'] or 0 for row in city_rows)
        city_second_sum = sum(row['Second Preference'] or 0 for row in city_rows)
        city_third_sum = sum(row['Third Preference'] or 0 for row in city_rows)
        course_sum = sum(row['Applied Count'] or 0 for row in course_rows)
        
        print(f"\n=== Cross-Validation Checks ===")
        print(f"CSV city first pref sum: {city_first_sum} (matches: {city_first_sum == city_prefs['first_total']})")
        print(f"CSV city second pref sum: {city_second_sum} (matches: {city_second_sum == city_prefs['second_total']})")
        print(f"CSV city third pref sum: {city_third_sum} (matches: {city_third_sum == city_prefs['third_total']})")
        print(f"CSV course applications sum: {course_sum} (matches: {course_sum == verification['course_applications']})")
        
        print("\n✅ Data verification complete!")
    finally:
        conn.close()


def clear_screen() -> None:
    if sys.platform.startswith("win"):
        _ = os.system("cls")
    else:
        _ = os.system("clear")


def run_menu() -> None:
    while True:
        clear_screen()
        print("+" + "=" * 42 + "+")
        print("|" + " Database Schema CLI ".center(42) + "|")
        print("+" + "=" * 42 + "+")
        print("| 1) Pull Database Schema".ljust(43) + "|")
        print("| 2) Fetch Generate Applied Verified Candidates CSV".ljust(43) + "|")
        print("| 3) Fetch Generate Applied Rejected Candidates CSV".ljust(43) + "|")
        print("| 4) Fetch Generate City Preference Candidates CSV".ljust(43) + "|")
        print("| 5) Fetch Generate Master Data Candidates CSV".ljust(43) + "|")
        print("| 6) Fetch Generate City Course Summary".ljust(43) + "|")
        print("| 7) Generate Final Master Data CSV".ljust(43) + "|")
        print("| 8) Exit".ljust(43) + "|")
        print("|" + "".ljust(42) + "|")
        print("| Tip: use --command pull-schema, --command fetch-verified-candidates,".ljust(43) + "|")
        print("| --command fetch-rejected-candidates, or".ljust(43) + "|")
        print("| --command fetch-city-preference-candidates,".ljust(43) + "|")
        print("| --command fetch-master-data-candidates,".ljust(43) + "|")
        print("| --command fetch-city-course-summary, or".ljust(43) + "|")
        print("| --command generate-final-master-data-csv".ljust(43) + "|")
        print("+" + "=" * 42 + "+")

        choice = input("Select an option: ").strip().lower()
        if choice in {"1", "pull-schema", "pull", "schema"}:
            pull_database_schema()
            input("\nPress Enter to return to the menu...")
        elif choice in {"2", "fetch-verified-candidates", "fetch-verified", "verified", "csv", "generate"}:
            fetch_verified_candidates_csv()
            input("\nPress Enter to return to the menu...")
        elif choice in {"3", "fetch-rejected-candidates", "fetch-rejected", "rejected"}:
            fetch_rejected_candidates_csv()
            input("\nPress Enter to return to the menu...")
        elif choice in {"4", "fetch-city-preference-candidates", "fetch-city-preference", "city-preference", "city"}:
            fetch_city_preference_candidates_csv()
            input("\nPress Enter to return to the menu...")
        elif choice in {"5", "fetch-master-data-candidates", "fetch-master-data", "master-data", "master"}:
            fetch_master_data_candidates_csv()
            input("\nPress Enter to return to the menu...")
        elif choice in {"6", "fetch-city-course-summary", "city-course-summary", "city-course", "summary-city-course", "summary_city_course"}:
            fetch_city_course_summary_csv()
            input("\nPress Enter to return to the menu...")
        elif choice in {"7", "generate-final-master-data-csv", "final-master-data", "final-master", "final"}:
            generate_final_master_data_csv()
            input("\nPress Enter to return to the menu...")
        elif choice in {"8", "exit", "quit", "q"}:
            print("\nGoodbye.")
            return
        else:
            print(f"\nInvalid option: {choice}. Please select 1, 2, 3, 4, 5, 6, 7, or 8.")
            input("Press Enter to try again...")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Database schema export CLI")
    parser.add_argument(
        "-c",
        "--command",
        choices=[
            "pull-schema",
            "fetch-verified-candidates",
            "fetch-rejected-candidates",
            "fetch-city-preference-candidates",
            "fetch-master-data-candidates",
            "fetch-city-course-summary",
            "generate-final-master-data-csv",
            "exit",
        ],
        help="Command to run",
    )
    parser.add_argument(
        "-o",
        "--output-file",
        default=DEFAULT_OUTPUT_PATH,
        help="Path to write the exported schema file",
    )
    return parser.parse_args()


def run_cli() -> None:
    args = parse_args()
    if args.command == "pull-schema":
        pull_database_schema(args.output_file)
        return

    if args.command == "fetch-verified-candidates":
        fetch_verified_candidates_csv()
        return

    if args.command == "fetch-rejected-candidates":
        fetch_rejected_candidates_csv()
        return

    if args.command == "fetch-city-preference-candidates":
        fetch_city_preference_candidates_csv()
        return

    if args.command == "fetch-master-data-candidates":
        fetch_master_data_candidates_csv()
        return

    if args.command == "fetch-city-course-summary":
        fetch_city_course_summary_csv()
        return

    if args.command == "generate-final-master-data-csv":
        generate_final_master_data_csv()
        return

    if args.command == "exit":
        print("Goodbye.")
        return

    run_menu()
