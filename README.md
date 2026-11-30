# FUW Central Store Management Information System (MIS)

An automated, web-based inventory and stock management system designed for the FUW Central Store. This system replaces the manual paper-based requisitions and ledgers with a real-time database system.

## Features
*   **Role-Based Access Control:** Maps the 9 official FUW store roles into distinct system permissions.
*   **Automated Stock Ledger:** Every issue and receipt automatically updates the stock levels.
*   **Negative Stock Prevention:** The system blocks the issuance of items if the requested quantity exceeds available stock.
*   **Requisition Workflow:** HODs request items, Store Managers approve, and Store Keepers fulfill them.

## Technology Stack
*   **Backend:** Python 3, Django
*   **Database:** MariaDB / MySQL
*   **Frontend:** Django Admin Templates, HTML/CSS

## Local Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Suzana-01/fuw-central-store
   cd fuw-central-store

2. **Create and activate a virtual environment:**

    ```bash
    python -m venv venv
    source venv/bin/activate # On windows use `venv\Scripts\activate`

    ```
3. **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4. **Database Setup (MariaDB)**:

Create a database named fuw_central_store.

Import the backup: ```mysql -u yourusername -p fuw_central_store < database_backup.sql```

Update central_store/settings.py with your database credentials.

Run the Server:

```bash
python manage.py runserver
```

6. **Access the System:**

Open your browser and go to http://127.0.0.1:8000/admin

Login with the superuser credentials.
