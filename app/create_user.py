from getpass import getpass

import mysql.connector
from auth import ROLES, create_user, ensure_users_table


def main():
    print("\n=== Hospital Management System ===")
    print("Create New User Account\n")

    full_name = input("Enter full name: ").strip()
    username = input("Enter username: ").strip()

    print("\nAvailable Roles:")
    for role in ROLES:
        print(f"- {role}")

    role = input("\nEnter role: ").strip().title()

    password = getpass("Enter password: ")
    confirm_password = getpass("Confirm password: ")

    if not full_name or not username or not password:
        print("Error: All fields are required.")
        return

    if role not in ROLES:
        print("Error: Invalid role.")
        return

    if len(password) < 8:
        print("Error: Password must be at least 8 characters.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    try:
        ensure_users_table()
        create_user(full_name, username, password, role)
        print(f"\n{role} account created successfully!")

    except mysql.connector.Error as error:
        print(f"\nDatabase error: {error}")


if __name__ == "__main__":
    main()
