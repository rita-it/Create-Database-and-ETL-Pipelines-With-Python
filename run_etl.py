from sqlalchemy import create_engine, engine,text
import pandas as pd

engine = create_engine("sqlite:///new_db.db",future=True,connect_args={"timeout":30,"check_same_thread":False})


with engine.begin() as conn:
    #Extract
    df = pd.read_sql("SELECT * FROM orders_raw",conn)

    #Transforms
    # 1. TypeCasting
    df["amount"] = pd.to_numeric(df["amount"],errors="coerce")
    df["created_at"] = pd.to_datetime(df["created_at"],errors="coerce")
    
    # 2. dropna (Null / NaN)
    df = df.dropna(subset=["amount","created_at"])

    # 3. fillna (unknown value)
    df["country"] = df["country"].fillna("unknown")
    df["channel"] = df["channel"].fillna("unknown_ch")

    # 4. dedupe
    df = df.sort_values(["created_at"])
    df = df.drop_duplicates(subset=["order_id"],keep="last")
  
    
    #Aggregate รวม
    df["date"] = df["created_at"].dt.date.astype(str)
    df_daily = df.groupby(["date","country"],as_index=False).agg(
        total_amount = ("amount","sum"),
        order_count = ("order_id","count"),
        avg_amount = ("amount","mean")
    )
    

    #Load delete -->> insert
    min_date = df_daily["date"].min()    
    max_date = df_daily["date"].max()    
    
    #delete
    conn.execute(text("""
    DELETE FROM daily_sales_sql WHERE date BETWEEN :d1 AND :d2
    """),{"d1":min_date,"d2":max_date})
    
    # insert
    df_daily.to_sql("daily_sales_sql",conn,if_exists="append",index=False)

output = pd.read_sql("SELECT * FROM daily_sales_sql ORDER BY date,country",engine)
print(output)