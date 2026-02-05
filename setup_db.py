from sqlalchemy import create_engine,text

engine = create_engine("sqlite:///new_db.db",future=True,connect_args={"timeout":30,"check_same_thread":False})

def setup():
    with engine.begin() as conn :
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS orders_raw(
        order_id TEXT,
        user TEXT,
        country TEXT,
        amount TEXT,
        channel TEXT,
        created_at TEXT
        );
        """))

        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS daily_sales_sql(
        date TEXT,
        country TEXT,
        total_amount REAL,
        order_count INTEGER,
        avg_amount REAL,
        PRIMARY KEY (date,country)
        );
        """))

        rows = [ 
            (1,"A","TH","100","web","2026-01-01 10:00:00"), 
            (1,"A","TH","100","web","2026-01-01 10:05:00"), 
            (2,"B",None,"50","app","2026-01-01 11:00:00"), 
            (3,"C","US","abc","web","2026-01-01 12:00:00"), 
            (4,"D","US",None,"app","2026-01-02 09:00:00"), 
            (5,"E","TH","200",None,"2026-01-02 10:00:00"), 
            (6,"F","US","300","web","2026-01-02 11:00:00"), 
        ]

        conn.exec_driver_sql ("""
        INSERT INTO orders_raw (order_id,user,country,amount,channel,created_at) VALUES (?,?,?,?,?,?)
        """,rows)
    

if __name__ == "__main__":
    setup()
    print("Success CREATE AND INSERT")