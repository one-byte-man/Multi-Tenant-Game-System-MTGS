# 🎮 Multi-Tenant Gaming System (MTGS)

[![MySQL](https://img.shields.io/badge/MySQL-8.0-blue?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-yellow?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Database-3NF](https://img.shields.io/badge/Schema-3NF_Normalized-success)](#-database-architecture--normalization)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**MTGS (Multi-Tenant Gaming System)** is a relational database backend and Business Intelligence (BI) analytics dashboard designed for game studios and independent game developers. It centralizes player authentication, in-game virtual economies, real-time telemetry sessions, drop-off/churn locations, and multi-channel monetization (IAP & Ads) across multiple games in a strictly isolated, multi-tenant environment.

---

## 📌 Table of Contents
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Database Schema & Normalization (3NF)](#-database-schema--normalization-3nf)
- [Analytics & Business Intelligence (BI)](#-analytics--business-intelligence-bi)
- [Tech Stack](#-tech-stack)
- [Project Directory Structure](#-project-directory-structure)
- [Installation & Getting Started](#-installation--getting-started)
- [Usage Guide](#-usage-guide)
  - [1. Data Seeding](#1-autonomous-data-seeding)
  - [2. BI Dashboard](#2-interactive-streamlit-bi-dashboard)
- [Security Features](#-security-features)
- [Roadmap](#-future-roadmap)
- [Author & Acknowledgments](#-author)

---

## 🌟 Key Features

* **Multi-Tenant Studio Isolation:** Logically isolates game studios (`DEVELOPER_ACCOUNT`), titles (`GAME`), and player profiles (`PLAYER`) via strict foreign key constraints.
* **Virtual Economy & Inventory Engine:** Manages dynamic store items (`VIRTUAL_ITEM`) and resolves Many-to-Many (`N:N`) inventory relations (`PLAYER_INVENTORY`).
* **Game Telemetry & Churn Tracking:** Tracks player session durations (`PLAYER_SESSION`), exit points, crash instances (`NULL` exit diagnostics), and custom in-game checkpoints (`TELEMETRY_LOCATION`).
* **Dual-Stream Monetization Tracking:** Records both In-App Purchases (`PLAYER_PURCHASE`) and ad impressions (`PLAYER_AD_LOG`) to calculate global or per-game Lifetime Value (LTV) without Cartesian product inflation.
* **Non-Destructive Soft Deletion:** Implements `IsActive` flags to preserve historical transaction ledgers and financial audit integrity.
* **Realistic Autonomous Data Seeding:** Python script leveraging `Faker` to seed realistic Free-to-Play distributions (e.g., 10% payer conversion rate, eCPM ad calculations, realistic session lengths).
* **Interactive Streamlit Web Dashboard:** A modular web app for table exploration, dynamic execution of complex SQL reports, and a sandbox SQL terminal with a safety firewall.

---

## 🏗 System Architecture

```
                 +-----------------------+
                 |   Developer Studios   |
                 +-----------+-----------+
                             | 1:N
                             v
                 +-----------------------+
                 |      Game Titles      |
                 +---+-------+-------+---+
                     |       |       |
      +--------------+       |       +---------------+
      | 1:N                  | 1:N                   | 1:N
      v                      v                       v
+------------+     +--------------------+   +--------------------+
|  Players   |     | Virtual Store/Item |   | Telemetry Location |
+---+----+---+     +---------+----------+   +---------+----------+
    |    |                   |                        |
    |    +-------+   +-------+                        |
    | 1:N        |   | 1:N                            |
    |            v   v                                |
    |      +------------------+                       |
    |      | Player Inventory |                       |
    |      +------------------+                       |
    |                                                 |
    +-------------------------------------------------+
    | (1:N Relations for Sessions, Purchases, Ad Logs)
    v
+------------------+  +------------------+  +------------------+
|  PLAYER_SESSION  |  | PLAYER_PURCHASE  |  |  PLAYER_AD_LOG   |
+------------------+  +------------------+  +------------------+
```

---

## 🗄 Database Schema & Normalization (3NF)

The database schema strictly adheres to **Third Normal Form (3NF)**:
1. **1NF (First Normal Form):** Every attribute is atomic (no comma-separated item arrays; resolved via `PLAYER_INVENTORY`). Primary keys are strictly defined.
2. **2NF (Second Normal Form):** All tables use surrogate single-column primary keys (eliminating partial dependencies). The composite junction table (`PLAYER_INVENTORY`) has fully dependent non-key attributes (`Quantity`).
3. **3NF (Third Normal Form):** Transitive dependencies are removed (e.g., studio metadata is linked via `DeveloperID` inside `GAME`, preventing studio name duplication across game records).

### Tables Overview (9 Relational Entities):
| Table | Description | Primary Key | Foreign Keys |
|---|---|---|---|
| `DEVELOPER_ACCOUNT` | Studio accounts, credentials, and timestamps | `DeveloperID` | - |
| `GAME` | Registered game titles & API integration keys | `GameID` | `DeveloperID` |
| `PLAYER` | Mobile player accounts, levels, and balances | `PlayerID` | `GameID` |
| `VIRTUAL_ITEM` | In-game store catalog and base pricing | `ItemID` | `GameID` |
| `PLAYER_INVENTORY` | Junction table resolving Player $\leftrightarrow$ Item | `InventoryID` | `PlayerID`, `ItemID` |
| `TELEMETRY_LOCATION` | In-game menus, UI screens, and level triggers | `LocationID` | `GameID` |
| `PLAYER_SESSION` | Session durations and churn/exit locations | `SessionID` | `PlayerID`, `ExitLocationID` |
| `PLAYER_PURCHASE` | Real-money IAP transactions ($ USD) | `PurchaseID` | `PlayerID`, `ItemID` |
| `PLAYER_AD_LOG` | Rewarded / Interstitial / Banner ad metrics | `AdLogID` | `PlayerID`, `LocationID` |

---

## 📊 Analytics & Business Intelligence (BI)

MTGS features pre-engineered SQL analytical queries located in `Database/queries.sql`:

1. **Grand Total Revenue:** Aggregates IAP purchases and estimated ad revenue across all games.
2. **Game-by-Game Revenue Breakdown (CTEs):** Utilizes Common Table Expressions (`WITH PurchaseData AS ...`, `WITH AdData AS ...`) to prevent Cartesian aggregation inflation during multi-table joins.
3. **VIP Player ("Whale") Analysis:** Ranks top 100 high-spending players to target retention deals and LiveOps VIP campaigns.
4. **Average Playtime per Game:** Calculates average player session duration (`TIMESTAMPDIFF(MINUTE, StartTime, EndTime)`), filtering out crash events.
5. **Drop-Off (Churn) Points:** Identifies top 15 in-game locations where player sessions terminate.
6. **Crash & Force-Quit Diagnostics:** Aggregates session dropouts where `ExitLocationID IS NULL` or `EndTime IS NULL`.

---

## 🛠 Tech Stack

* **Database Engine:** MySQL 8.0+
* **GUI / Query Design:** MySQL Workbench
* **Backend Scripting & Seeding:** Python 3.10+
* **Libraries:**
  * `mysql-connector-python` - Database driver & session management
  * `faker` - Realistic synthetic data generation (UUIDs, usernames, timestamps)
  * `pandas` - Query result manipulation and tabular analysis
  * `streamlit` - Interactive admin web dashboard

---

## 📁 Project Directory Structure

```text
Multi-Tenant-Gaming-System/
├── Database/
│   ├── create_tables.sql       # DDL schema definition (Tables, Constraints, Indexes)
│   └── queries.sql             # Analytical BI queries, CTEs, and audit reports
├── Python_Codes/
│   ├── app.py                  # Streamlit Admin & BI Web Dashboard
│   └── mock_generator.py       # Autonomous high-volume test data seeder
├── docs/                       # Project reports, diagrams, and ER schemas
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## 🚀 Installation & Getting Started

### 1. Prerequisites
* [MySQL Community Server](https://dev.mysql.com/downloads/mysql/) (v8.0 or newer)
* [Python 3.10+](https://www.python.org/downloads/)

### 2. Clone Repository
```bash
git clone https://github.com/<your-username>/Multi-Tenant-Gaming-System.git
cd Multi-Tenant-Gaming-System
```

### 3. Setup Virtual Environment & Dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

*(If `requirements.txt` is not created yet, install directly: `pip install mysql-connector-python faker pandas streamlit`)*

### 4. Initialize Database Schema
Open MySQL Workbench or MySQL CLI:
```sql
SOURCE Database/create_tables.sql;
```
*Or execute the contents of `Database/create_tables.sql` in your query editor to create the `mtgs_database` schema.*

---

## 💻 Usage Guide

### 1. Autonomous Data Seeding
Configure your MySQL credentials in `Python_Codes/mock_generator.py`:
```python
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_PASSWORD", 
    database="mtgs_database" 
)
```
Uncomment the desired seeder functions inside `if __name__ == "__main__":` and execute:
```bash
python Python_Codes/mock_generator.py
```
*This populates developers, games, players, store items, inventories, sessions, and telemetry logs.*

### 2. Interactive Streamlit BI Dashboard
Configure the database credentials in `Python_Codes/app.py` and start the web interface:
```bash
streamlit run Python_Codes/app.py
```

#### Dashboard Modules:
* **📂 Explore Tables:** View raw table data directly in searchable Pandas dataframes with dynamic limits.
* **📊 Business Intelligence (BI):** Dynamically parses `Database/queries.sql`, presents SQL code in an expander, and executes live BI reports.
* **💻 Terminal (Custom SQL):** An in-browser query console with query history and a built-in safety firewall.

---

## 🛡 Security Features

* **Application Firewall:** The custom SQL terminal inside `app.py` strictly verifies query syntax, allowing only read-only `SELECT` statements. Data modification operations (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `TRUNCATE`) are blocked to safeguard test data.
* **Soft-Deletion Policy:** Accounts feature an `IsActive` flag. Soft-deleted accounts retain their historical financial and telemetry records for fiscal reporting.
* **Multi-Tenant Protection:** Composite constraints (e.g., `unique_player_per_game`) and cascade relationships prevent cross-tenant record contamination.

---

## 🔮 Future Roadmap

- [ ] **RESTful API Layer:** Build FastAPI / ASP.NET Core endpoints for real-time Unity/C# telemetry tracking.
- [ ] **Unity SDK:** Custom Unity package for automated heartbeat pings, session initiation, and store IAP logging.
- [ ] **Hybrid Datastore Architecture:** Migrate high-frequency telemetry events (`PLAYER_SESSION`) to a distributed NoSQL engine (e.g., MongoDB/ClickHouse) while maintaining ACID compliance for payments in MySQL.
- [ ] **Tenant Auth:** Add JWT-based multi-tenant authentication for individual studio admin portals.

---

## 👨‍💻 Author

* **Ahmet Akpınar** - *Computer Engineering Student, Ankara University*
* **Course:** COM2058 Database Management (Spring 2026)
* **GitHub:** [@one-byte-man](https://github.com/one-byte-man)
