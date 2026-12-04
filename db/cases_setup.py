from db.connection import get_connection


def create_cases_table():
    """Create the cases table if it does not already exist."""
    sql = """
    CREATE TABLE IF NOT EXISTS public.cases (
        cin VARCHAR(21) PRIMARY KEY,
        company_name TEXT,
        status TEXT NOT NULL,
        risk_score NUMERIC(4, 2) NOT NULL DEFAULT 0,
        reasons JSONB NOT NULL DEFAULT '[]'::jsonb,
        evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
        explanation TEXT,
        reviewer_decision TEXT NOT NULL DEFAULT 'PENDING',
        reviewer_note TEXT,
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            conn.commit()


if __name__ == "__main__":
    create_cases_table()
    print("cases table is ready.")
