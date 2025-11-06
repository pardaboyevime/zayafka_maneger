from typing import Optional, Any, List, Tuple, Union
import psycopg2
from psycopg2 import sql, OperationalError, DatabaseError
from psycopg2.pool import SimpleConnectionPool

# -------------------------
# 1) Simple one-off function
# -------------------------
def execute_query(
    dsn: Union[str, dict],
    query: str,
    params: Optional[Union[Tuple, List]] = None,
    fetch: Optional[str] = "all",  # "all", "one", or None
    commit: bool = False,
    timeout: Optional[int] = None,
) -> Optional[Union[List[Tuple[Any, ...]], Tuple[Any, ...], int]]:
    """
    Execute a query using a fresh connection (best for scripts/tests).
    - dsn: connection string or dict with connection args
    - query: SQL query with %s placeholders
    - params: tuple/list of parameters
    - fetch: "all" -> fetchall(), "one" -> fetchone(), None -> don't fetch
    - commit: whether to commit (for INSERT/UPDATE/DELETE)
    - timeout: optional statement timeout in seconds (sets local session timeout)
    Returns fetched rows or rowcount (if no fetch).
    """
    conn = None
    try:
        # Allow passing either DSN string or kwargs dict
        if isinstance(dsn, dict):
            conn = psycopg2.connect(**dsn)
        else:
            conn = psycopg2.connect(dsn)

        # Optionally set statement timeout (milliseconds)
        if timeout is not None:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL statement_timeout = %s", (int(timeout * 1000),))

        with conn.cursor() as cur:
            cur.execute(query, params)
            result = None
            if fetch == "all":
                result = cur.fetchall()
            elif fetch == "one":
                result = cur.fetchone()
            else:
                # no fetch requested
                result = cur.rowcount

        if commit:
            conn.commit()

        return result

    except (OperationalError, DatabaseError) as e:
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        # Re-raise or return None depending on your preference; here we re-raise with context
        raise
    finally:
        if conn:
            conn.close()


# ----------------------------------------
# 2) Connection-pool-aware executor (recommended for servers)
# ----------------------------------------
def pool_execute_query(
    pool: SimpleConnectionPool,
    query: str,
    params: Optional[Union[Tuple, List]] = None,
    fetch: Optional[str] = "all",
    commit: bool = False,
    timeout: Optional[int] = None,
):
    """
    Execute a query using a connection from a SimpleConnectionPool.
    Returns fetched rows or rowcount.
    """
    conn = None
    try:
        conn = pool.getconn()
        # Use context manager for cursor
        with conn.cursor() as cur:
            if timeout is not None:
                cur.execute("SET LOCAL statement_timeout = %s", (int(timeout * 1000),))
            cur.execute(query, params)
            if fetch == "all":
                result = cur.fetchall()
            elif fetch == "one":
                result = cur.fetchone()
            else:
                result = cur.rowcount

        if commit:
            conn.commit()
        return result

    except (OperationalError, DatabaseError):
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        raise
    finally:
        if conn:
            pool.putconn(conn)


# -------------------------
# Example usage
# -------------------------
if __name__ == "__main__":
    # Example DSN dict
    DSN = {
        "host": "localhost",
        "port": 5432,
        "dbname": "testdb",
        "user": "postgres",
        "password": "12345",
    }

    # 1) Simple select
    rows = execute_query(DSN, "SELECT id, name FROM students WHERE age > %s", (16,), fetch="all")
    print("Rows:", rows)

    # 2) Insert example (one-off)
    n = execute_query(DSN, "INSERT INTO students (name, age) VALUES (%s, %s)", ("Aziza", 17), commit=True, fetch=None)
    print("Inserted rowcount:", n)

    # 3) Using a connection pool (recommended for web apps)
    pool = SimpleConnectionPool(minconn=1, maxconn=10, **DSN)
    try:
        students = pool_execute_query(pool, "SELECT * FROM students LIMIT %s", (5,), fetch="all")
        print("From pool:", students)
    finally:
        pool.closeall()
