#
# Quick script to automate cps datapull
#
import sys
import oracledb
import pandas as pd
from tqdm import tqdm

# Connection string

dsn = """
(DESCRIPTION=
  (CONNECT_TIMEOUT=90)
  (RETRY_COUNT=50)
  (RETRY_DELAY=3)
  (TRANSPORT_CONNECT_TIMEOUT=3)
  (ADDRESS_LIST=
    (LOAD_BALANCE=ON)
    (ADDRESS=(PROTOCOL=TCP)(HOST=fsexa06clu04-scan1.unix.cosng.net)(PORT=1521))
  )
  (CONNECT_DATA=(SERVICE_NAME=cps_c_q7))
)
"""

# Script has one optional mode, supply a number to set a fetch amount, none for all
# optional limit: python3 sql.py 50

limit = None
if len(sys.argv) > 1:
    try:
        limit = int(sys.argv[1])
        if limit <= 0:
            raise ValueError("limit must be > 0")
    except ValueError as e:
        print(f"ERROR: Invalid limit argument: {sys.argv[1]} ({e})")
        sys.exit(2)

# Poorly created try loop looking for network errors, currently inefficiate due the absurd timeout on the connection string
# TODO nc solution?

try:
    conn = oracledb.connect(user="es", password="es", dsn=dsn)
    cur = conn.cursor()
    cur.execute("select 1 from dual")
    cur.fetchone()
    cur.close()
except oracledb.Error as e:
    print("ERROR: Failed to connect to Oracle")
    print(e)
    sys.exit(1)

# SQL query

sql = """
SELECT
    BRUKER.PERSONNR,
    AVTALE.BANK_ID,
    KUNDE.FORETAKSNR,
    AVTALE.AVTALE_ID,
    CASE
        WHEN BRUKERTYPE.NAVN = 'Adm m/Kort' THEN 'Admin'
        WHEN BRUKERTYPE.NAVN = 'Bruker m/Kort' THEN 'Bruker'
        ELSE BRUKERTYPE.NAVN
    END AS BRUKERTYPE
FROM BRUKER
LEFT JOIN AVTALE
  ON AVTALE.AVTALE_ID = BRUKER.AVTALE_ID
LEFT JOIN BRUKERTYPE
  ON BRUKERTYPE.BRUKERTYPE_ID = BRUKER.BRUKERTYPE_ID
LEFT JOIN KUNDE
  ON KUNDE.KUNDE_ID = AVTALE.KUNDE_ID
WHERE PERSONNR IS NOT NULL
"""

if limit is not None:
    sql += f"\nFETCH FIRST {limit} ROWS ONLY"

# Main

cur = conn.cursor()
cur.execute(sql)

columns = [d[0] for d in cur.description]

rows = []
for row in tqdm(cur, desc="Fetching", unit="rows"):
    rows.append(row)

df = pd.DataFrame(rows, columns=columns)
df.to_excel("pac_data.xlsx", index=False)

cur.close()
conn.close()

print("Wrote pac_data.xlsx")
