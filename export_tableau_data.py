import sqlite3
import pandas as pd

conn = sqlite3.connect('data/retail360.db')

# Daily sales trend, broken down by segment
daily_segment = pd.read_sql("""
    SELECT t.Date, s.SegmentName, SUM(t.Sales) as TotalSales, AVG(t.Sales) as AvgSales
    FROM train t
    LEFT JOIN store s ON t.Store = s.Store
    GROUP BY t.Date, s.SegmentName
    ORDER BY t.Date
""", conn)
daily_segment.to_csv('tableau_data/daily_segment_sales.csv', index=False)

# Store-level summary: attributes + actual performance
store_summary = pd.read_sql("""
    SELECT s.*, AVG(t.Sales) as AvgSales, SUM(t.Sales) as TotalSales
    FROM store s
    LEFT JOIN train t ON s.Store = t.Store
    GROUP BY s.Store
""", conn)
store_summary.to_csv('tableau_data/store_summary.csv', index=False)

conn.close()
print("Exported both CSVs to tableau_data/")