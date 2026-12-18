
"""
Campus Lost and Found System
Alamein International University - Faculty of Computer Science & Engineering
Course: Data Structures (CSE111)

Team Members:
1. Nader Elsayed Elsadat - 24102666
2. Mohammed Ashraf Ali - 25102362
3. Ahmed Wael Abdelmuttalib - 24102110
4. Abdalla Tarek Morsy Ebrahim - 24102104
5. Mazen Essam Mohammed - 24100606
"""

import sys

from database.database import initialize_database
from interfaces.console import run_console


def main():
    """Initialize and run Campus Lost and Found System."""

    initialize_database()

    if "--gui" in sys.argv:
        from interfaces.gui.app import run_app
        run_app()
        return

    print("=" * 50)
    print("       CAMPUS LOST AND FOUND SYSTEM")
    print("=" * 50)

    run_console()


if __name__ == "__main__":
    main()
