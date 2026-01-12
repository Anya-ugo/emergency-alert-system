#!/usr/bin/env python
"""
Export Django users (username, email) to CSV.
Passwords are not exported (Django stores salted hashes and they cannot be recovered).

Usage:
  python export_users.py [output_csv]

Default output: users_export.csv in the current directory.
"""
import os
import sys
import csv

# Ensure we can import the Django project settings when run from backend/
if not os.environ.get("DJANGO_SETTINGS_MODULE"):
    os.environ["DJANGO_SETTINGS_MODULE"] = "emergency_backend.settings"

import django

django.setup()

from django.contrib.auth import get_user_model


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "users_export.csv"
    User = get_user_model()

    rows = list(
        User.objects.values(
            "id", "username", "email", "is_staff", "is_superuser", "date_joined"
        )
    )

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "id",
                "username",
                "email",
                "is_staff",
                "is_superuser",
                "date_joined",
            ],
        )
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    print(f"Exported {len(rows)} users to {out_path}")


if __name__ == "__main__":
    main()
