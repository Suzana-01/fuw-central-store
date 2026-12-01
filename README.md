# FUW Central Store Management Information System

A web-based inventory and stock management system developed for the Federal University of Wukari (FUW) Central Store.

The system aims to replace manual paper-based requisitions and stock ledgers with a centralised database-driven application.

## Features

- Role-based access control for store operations.
- Inventory and stock management.
- Automated stock ledger.
- Prevention of issuing quantities greater than available stock.
- Departmental requisition and approval workflow.
- Administrative dashboard for managing inventory, users, departments and suppliers.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3 |
| Web framework | Django 6.1.3 |
| Database | MariaDB / MySQL |
| Database driver | mysqlclient |
| Environment configuration | python-dotenv |
| Frontend | HTML, CSS, Django templates |

---

# Installation Guide

## 1. Windows Installation (WSL2 + Ubuntu)

**Recommended for all Windows users:** Run this project inside Ubuntu using Windows Subsystem for Linux (WSL2).

Do not attempt to run the Linux installation commands directly in Windows PowerShell.

### Step 1: Install WSL2 and Ubuntu

Open PowerShell as Administrator and execute:

```powershell
wsl --install -d Ubuntu
```

Restart your computer if prompted.

After restarting:

1. Open Ubuntu from the Windows Start Menu.
2. Complete the initial Ubuntu setup.
3. Create your Linux username and password.

Verify that WSL2 is being used:

```powershell
wsl -l -v
```

The Ubuntu distribution should show version 2.

### Step 2: Update Ubuntu

Inside the Ubuntu terminal:

```bash
sudo apt update && sudo apt upgrade -y
```

### Step 3: Install required packages

```bash
sudo apt install -y git python3 python3-venv python3-pip python3-dev build-essential pkg-config default-libmysqlclient-dev mariadb-server mariadb-client
```

Check Python:

```bash
python3 --version
```

**Requirement:** Python 3.12 or newer.

Check MariaDB:

```bash
mariadb --version
```

**Requirement:** MariaDB 10.11 or newer.

### Step 4: Start MariaDB

```bash
sudo service mariadb start
```

Check its status:

```bash
sudo service mariadb status
```

### Step 5: Create the project database

Open MariaDB:

```bash
sudo mariadb
```

Execute:

```sql
CREATE DATABASE fuw_central_store
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER 'fuw_admin'@'127.0.0.1'
IDENTIFIED BY 'YOUR_STRONG_PASSWORD';

GRANT ALL PRIVILEGES ON fuw_central_store.*
TO 'fuw_admin'@'127.0.0.1';

FLUSH PRIVILEGES;

EXIT;
```

Replace `YOUR_STRONG_PASSWORD` with a password of your choice.

Keep this password safe. You will need it in the next steps.

### Step 6: Clone the GitHub repository

```bash
git clone https://github.com/Suzana-01/fuw-central-store.git
```

Enter the project directory:

```bash
cd fuw-central-store
```

### Step 7: Create a Python virtual environment

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

You should now see `(venv)` in your terminal prompt.

### Step 8: Install Python dependencies

```bash
python -m pip install --upgrade pip
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

### Step 9: Restore the supplied database backup

The repository contains a database backup named:

`database_backup.sql`

This backup contains the database structure and sample records required to get started.

**Important:** Restore the backup into the empty `fuw_central_store` database created in Step 5. The SQL file contains DROP TABLE statements, so do not import it into a database containing records you need to preserve.

From the project root, run:

```bash
mariadb -h 127.0.0.1 -u fuw_admin -p fuw_central_store < database_backup.sql
```

Enter the MariaDB password when prompted.

If successful, the database will contain the supplied tables and sample records.

### Step 10: Configure environment variables

Generate a Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated key.

Create the environment file:

```bash
nano .env
```

Add:

```dotenv
DJANGO_SECRET_KEY='YOUR_GENERATED_SECRET_KEY'
DJANGO_DEBUG=True

DB_NAME=fuw_central_store
DB_USER=fuw_admin
DB_PASSWORD='YOUR_STRONG_PASSWORD'
DB_HOST=127.0.0.1
DB_PORT=3306
```

Replace the placeholders with your own generated secret key and MariaDB password.

Save the file:

- Press `CTRL + O`
- Press `Enter`
- Press `CTRL + X`

**Security:** Never commit or upload `.env` to GitHub.

### Step 11: Apply database migrations

Run:

```bash
python manage.py migrate
```

This applies any migrations that are not already recorded in the restored database.

### Step 12: Create your own administrator account

Each developer should create their own administrator account:

```bash
python manage.py createsuperuser
```

Follow the prompts.

### Step 13: Start the application

```bash
python manage.py runserver
```

### Step 14: Access the application

Open your Windows browser and visit:

http://127.0.0.1:8000/admin/

Log in with the administrator account you created.

You should now be able to explore the FUW Central Store Management Information System with the supplied sample inventory records.

---

# 2. Linux Installation (Ubuntu / Debian)

Linux users can install and run the project natively without WSL.

### Step 1: Install dependencies

```bash
sudo apt update

sudo apt install -y git python3 python3-venv python3-pip python3-dev build-essential pkg-config default-libmysqlclient-dev mariadb-server mariadb-client
```

Ensure Python 3.12 or newer and MariaDB 10.11 or newer are installed.

### Step 2: Start MariaDB

```bash
sudo service mariadb start
```

### Step 3: Create the database and user

```bash
sudo mariadb
```

Execute the SQL database creation commands from Step 5 of the Windows installation guide.

### Step 4: Clone the repository

```bash
git clone https://github.com/Suzana-01/fuw-central-store.git

cd fuw-central-store
```

### Step 5: Create and activate a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### Step 6: Install dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### Step 7: Restore the database backup

```bash
mariadb -h 127.0.0.1 -u fuw_admin -p fuw_central_store < database_backup.sql
```

### Step 8: Configure environment variables

Follow Step 10 of the Windows installation guide to generate your Django secret key and create the `.env` file.

### Step 9: Apply migrations

```bash
python manage.py migrate
```

### Step 10: Create an administrator account

```bash
python manage.py createsuperuser
```

### Step 11: Run the application

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/admin/

---

# 3. Common Problems and Solutions

### Problem: mysqlclient installation fails

Install the required development libraries:

```bash
sudo apt install -y build-essential pkg-config default-libmysqlclient-dev python3-dev
```

Then reinstall:

```bash
pip install -r requirements.txt
```

### Problem: Cannot connect to MariaDB

Check the MariaDB service:

```bash
sudo service mariadb status
```

Start it if necessary:

```bash
sudo service mariadb start
```

Also verify your database credentials in `.env`.

### Problem: Database restoration fails

Check that:

- MariaDB is running.
- The database `fuw_central_store` exists.
- The database user has sufficient privileges.
- You are running the import command from the project root.
- You are importing into an empty database.

### Problem: Missing environment variables

Verify that:

- The file is named `.env`.
- It is in the project root, alongside `manage.py`.
- All required environment variables are present.
- You are running commands from the project directory.

### Problem: ModuleNotFoundError

Activate the virtual environment:

```bash
source venv/bin/activate
```

Then install dependencies:

```bash
pip install -r requirements.txt
```

### Problem: Port 8000 is already in use

Use another port:

```bash
python manage.py runserver 8001
```

Visit:

http://127.0.0.1:8001/admin/

---

# 4. Important Notes for Team Members

1. Each developer should create their own `.env` file and database credentials.
2. The supplied SQL backup is a snapshot. Each developer will have an independent local database; changes made on one computer will not automatically appear on another.
3. Each developer should create their own administrator account.
4. Do not upload passwords, secret keys or private database credentials to GitHub.
5. When the project models change, developers should pull the latest code and run `python manage.py migrate`.
6. On Windows, keep the project inside the Ubuntu filesystem and execute development commands through Ubuntu.
7. The Django development server is for local development and testing, not production deployment.

## Repository

GitHub: https://github.com/Suzana-01/fuw-central-store

## Contributing

Team members should coordinate changes through Git branches and pull requests to avoid overwriting one another's work.
