import os
import random
import sqlite3
from datetime import datetime, timedelta

DB_PATH = "datalens_demo.db"
random.seed(42)

NOW = datetime.now()
D30 = NOW - timedelta(days=30)
D90 = NOW - timedelta(days=90)
D365 = NOW - timedelta(days=365)
D2Y = NOW - timedelta(days=730)

BRANCHES = [
    ("BR001", "Karachi Main Branch", "Karachi"),
    ("BR002", "Karachi North Branch", "Karachi"),
    ("BR003", "Karachi South Branch", "Karachi"),
    ("BR004", "Karachi Clifton Branch", "Karachi"),
    ("BR005", "Karachi PECHS Branch", "Karachi"),
    ("BR006", "Karachi Gulshan Branch", "Karachi"),
    ("BR007", "Lahore Main Branch", "Lahore"),
    ("BR008", "Lahore Gulberg Branch", "Lahore"),
    ("BR009", "Lahore DHA Branch", "Lahore"),
    ("BR010", "Islamabad Blue Area Branch", "Islamabad"),
    ("BR011", "Islamabad F-7 Branch", "Islamabad"),
    ("BR012", "Rawalpindi Saddar Branch", "Rawalpindi"),
    ("BR013", "Faisalabad Main Branch", "Faisalabad"),
    ("BR014", "Multan Cantt Branch", "Multan"),
    ("BR015", "Peshawar Main Branch", "Peshawar"),
]

CITY_POOL = ["Karachi"] * 35 + ["Lahore"] * 20 + ["Islamabad"] * 12 + ["Rawalpindi"] * 8 + ["Faisalabad"] * 8 + ["Multan"] * 9 + ["Peshawar"] * 8
CHANNELS = ["ATM"] * 35 + ["POS"] * 20 + ["Mobile Banking"] * 20 + ["Internet Banking"] * 15 + ["Branch Teller"] * 10
TRAN_TYPES = [("CASH_WD", "Cash Withdrawal"), ("CASH_DEP", "Cash Deposit"), ("IBFT", "Interbank Fund Transfer"), ("BILL_PAY", "Bill Payment")]
SUCCESS = [("00", "Approved")] * 75
FAILURES = [("51", "Insufficient Funds"), ("54", "Expired Card"), ("55", "Invalid PIN"), ("57", "Transaction Not Permitted"), ("91", "Issuer Unavailable"), ("96", "System Malfunction")]
RESPONSE_POOL = SUCCESS + FAILURES


def rand_date(start: datetime, end: datetime) -> datetime:
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


def fmt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


DDL = """
CREATE TABLE IF NOT EXISTS BRANCH (
    ENTITY_ID TEXT NOT NULL DEFAULT 'MBL', BRANCH_CODE TEXT NOT NULL, BRANCH_NAME TEXT NOT NULL, CITY_CODE TEXT NOT NULL,
    MANAGER_NAME TEXT, ADDRESS_1 TEXT, CREATED_ON TEXT NOT NULL, UPDATED_ON TEXT NOT NULL, PRIMARY KEY (ENTITY_ID, BRANCH_CODE)
);
CREATE TABLE IF NOT EXISTS CUSTOMER (
    SYSTEM_ID TEXT NOT NULL DEFAULT 'CORE', RELATIONSHIP_NUM TEXT NOT NULL, ENTITY_ID TEXT NOT NULL DEFAULT 'MBL', FULL_NAME TEXT NOT NULL,
    GENDER_CODE TEXT NOT NULL, DATE_OF_BIRTH TEXT, HOME_CITY TEXT, MOBILE_PHONE TEXT, PRIMARY_EMAIL TEXT, BRANCH_CODE TEXT NOT NULL,
    SEGMENT_CODE TEXT NOT NULL, CUST_STATUS_CODE TEXT NOT NULL, CUSTOMER_NIN TEXT, CREATED_ON TEXT NOT NULL, UPDATED_ON TEXT NOT NULL,
    PRIMARY KEY (SYSTEM_ID, RELATIONSHIP_NUM, ENTITY_ID)
);
CREATE TABLE IF NOT EXISTS ACCOUNT (
    ENTITY_ID TEXT NOT NULL DEFAULT 'MBL', SYSTEM_ID TEXT NOT NULL DEFAULT 'CORE', ACCOUNT_NUM TEXT NOT NULL, ACCOUNT_TITLE TEXT, BRANCH_CODE TEXT NOT NULL,
    ACCT_TYPE_CODE TEXT NOT NULL, ACCT_STATUS_CODE TEXT NOT NULL, CURRENCY_CODE TEXT NOT NULL DEFAULT 'PKR', CITY TEXT, OPENED_DATE TEXT,
    AVAILABLE_BALANCE REAL DEFAULT 0, LEDGER_BALANCE REAL DEFAULT 0, CREATED_ON TEXT NOT NULL, UPDATED_ON TEXT NOT NULL,
    PRIMARY KEY (ENTITY_ID, SYSTEM_ID, ACCOUNT_NUM)
);
CREATE TABLE IF NOT EXISTS CUSTOMER_ACCOUNT (
    RELATIONSHIP_NUM TEXT NOT NULL, ACCOUNT_NUM TEXT NOT NULL, ENTITY_ID TEXT NOT NULL DEFAULT 'MBL', SYSTEM_ID TEXT NOT NULL DEFAULT 'CORE',
    Customer_Flag INTEGER DEFAULT 1, Account_Flag INTEGER DEFAULT 1, CREATED_ON TEXT NOT NULL, UPDATED_ON TEXT NOT NULL,
    PRIMARY KEY (RELATIONSHIP_NUM, ACCOUNT_NUM, ENTITY_ID, SYSTEM_ID)
);
CREATE TABLE IF NOT EXISTS TRANSACTION_SUMMARY (
    LOG_ID INTEGER PRIMARY KEY AUTOINCREMENT, TRAN_DATE TEXT NOT NULL, RECEIVED_DATE TEXT NOT NULL, CHANNEL_NAME TEXT NOT NULL, NETWORK_NAME TEXT NOT NULL DEFAULT 'DATALENS',
    TRAN_CODE TEXT NOT NULL, TRAN_NAME TEXT NOT NULL, RESPONSE_CODE TEXT NOT NULL, RESPONSE_NAME TEXT NOT NULL, FROM_ACCOUNT_NUM TEXT,
    TRAN_AMOUNT REAL, TRAN_CURRENCY TEXT DEFAULT 'PKR', TERMINAL_ID TEXT, BRANCH_CODE TEXT, NODE_ID INTEGER DEFAULT 1, CREATED_ON TEXT NOT NULL, UPDATED_ON TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS AUDIT_LOG (
    ID INTEGER PRIMARY KEY AUTOINCREMENT, USER_ID TEXT NOT NULL, USER_ROLE TEXT NOT NULL, NL_QUERY TEXT NOT NULL, GENERATED_SQL TEXT NOT NULL,
    ROW_COUNT INTEGER, EXEC_MS INTEGER, CREATED_ON TEXT NOT NULL
);
"""


def main() -> None:
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(DDL)

    branch_rows = [("MBL", c, n, city, f"Manager {i+1}", f"{i+1} Main Road", fmt(D365), fmt(NOW)) for i, (c, n, city) in enumerate(BRANCHES)]
    cur.executemany("INSERT INTO BRANCH (ENTITY_ID,BRANCH_CODE,BRANCH_NAME,CITY_CODE,MANAGER_NAME,ADDRESS_1,CREATED_ON,UPDATED_ON) VALUES (?,?,?,?,?,?,?,?)", branch_rows)

    for i in range(1, 1001):
        city = random.choice(CITY_POOL)
        branch = random.choice([b[0] for b in BRANCHES if b[2] == city] or ["BR001"])
        cur.execute(
            "INSERT INTO CUSTOMER (SYSTEM_ID,RELATIONSHIP_NUM,ENTITY_ID,FULL_NAME,GENDER_CODE,DATE_OF_BIRTH,HOME_CITY,MOBILE_PHONE,PRIMARY_EMAIL,BRANCH_CODE,SEGMENT_CODE,CUST_STATUS_CODE,CUSTOMER_NIN,CREATED_ON,UPDATED_ON) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("CORE", f"REL{i:06d}", "MBL", f"Customer {i}", random.choice(["M", "F"]), fmt(rand_date(datetime(1965, 1, 1), datetime(2002, 12, 31))), city, f"03{random.randint(100000000, 499999999)}", f"customer{i}@demo.com", branch, random.choice(["RETAIL", "SME", "CORPORATE", "PRIORITY"]), random.choice(["ACTIVE"] * 9 + ["INACTIVE"]), f"{random.randint(10000,99999)}-{random.randint(1000000,9999999)}-{random.randint(1,9)}", fmt(rand_date(D2Y, NOW)), fmt(NOW)),
        )

    accounts = []
    for i in range(1, 1201):
        acct_num = f"PK{i:010d}"
        rel_num = f"REL{min(i,1000):06d}"
        city = random.choice(CITY_POOL)
        branch = random.choice([b[0] for b in BRANCHES if b[2] == city] or ["BR001"])
        r = random.random()
        opened = rand_date(D30, NOW) if r < 0.40 else rand_date(D365, D30) if r < 0.70 else rand_date(D2Y, D365)
        bal = round(random.uniform(500, 10000000), 2)
        cur.execute(
            "INSERT INTO ACCOUNT (ENTITY_ID,SYSTEM_ID,ACCOUNT_NUM,ACCOUNT_TITLE,BRANCH_CODE,ACCT_TYPE_CODE,ACCT_STATUS_CODE,CURRENCY_CODE,CITY,OPENED_DATE,AVAILABLE_BALANCE,LEDGER_BALANCE,CREATED_ON,UPDATED_ON) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("MBL", "CORE", acct_num, f"Acct {i}", branch, random.choice(["SAVINGS", "CURRENT", "ROZANA", "PREMIUM_SAVINGS"]), random.choice(["ACTIVE"] * 8 + ["DORMANT"] * 1 + ["CLOSED"] * 1), "PKR", city, fmt(opened), bal, bal, fmt(opened), fmt(opened)),
        )
        cur.execute(
            "INSERT INTO CUSTOMER_ACCOUNT (RELATIONSHIP_NUM,ACCOUNT_NUM,ENTITY_ID,SYSTEM_ID,Customer_Flag,Account_Flag,CREATED_ON,UPDATED_ON) VALUES (?,?,?,?,?,?,?,?)",
            (rel_num, acct_num, "MBL", "CORE", 1, 1, fmt(opened), fmt(opened)),
        )
        accounts.append(acct_num)

    for _ in range(25000):
        channel = random.choice(CHANNELS)
        tcode, tname = random.choice(TRAN_TYPES)
        tran_dt = rand_date(D90, NOW) if channel == "ATM" and random.random() < 0.40 else rand_date(D2Y, NOW)
        code, name = random.choice(FAILURES if channel == "ATM" and random.random() < 0.30 else RESPONSE_POOL)
        cur.execute(
            "INSERT INTO TRANSACTION_SUMMARY (TRAN_DATE,RECEIVED_DATE,CHANNEL_NAME,NETWORK_NAME,TRAN_CODE,TRAN_NAME,RESPONSE_CODE,RESPONSE_NAME,FROM_ACCOUNT_NUM,TRAN_AMOUNT,TRAN_CURRENCY,TERMINAL_ID,BRANCH_CODE,NODE_ID,CREATED_ON,UPDATED_ON) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (fmt(tran_dt), fmt(tran_dt), channel, "DATALENS", tcode, tname, code, name, random.choice(accounts), round(random.uniform(100, 5000000), 2), "PKR", f"TRM{random.randint(1000,9999)}", random.choice(BRANCHES)[0], 1, fmt(tran_dt), fmt(tran_dt)),
        )

    conn.commit()
    for table in ["BRANCH", "CUSTOMER", "ACCOUNT", "CUSTOMER_ACCOUNT", "TRANSACTION_SUMMARY"]:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count}")
    conn.close()
    print(f"Database saved: {DB_PATH}")


if __name__ == "__main__":
    main()
