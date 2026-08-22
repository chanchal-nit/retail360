from flask import Flask, request, render_template
import joblib
import pandas as pd
import sqlite3

app = Flask(__name__)
model = joblib.load('models/demand_forecaster_model.pkl', mmap_mode='r')

@app.route('/')
def home():
    return "Retail360 is running!"
@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('data/retail360.db')

    total_sales = pd.read_sql("SELECT SUM(Sales) as total FROM train", conn).iloc[0]['total']
    avg_sales = pd.read_sql("SELECT AVG(Sales) as avg FROM train", conn).iloc[0]['avg']
    total_stores = pd.read_sql("SELECT COUNT(DISTINCT Store) as cnt FROM store", conn).iloc[0]['cnt']

    dow_sales = pd.read_sql("""
        SELECT DayOfWeek, AVG(Sales) as avg_sales
        FROM train GROUP BY DayOfWeek ORDER BY DayOfWeek
    """, conn)

    segment_sales = pd.read_sql("""
        SELECT s.SegmentName, AVG(t.Sales) as avg_sales
        FROM train t
        LEFT JOIN store s ON t.Store = s.Store
        GROUP BY s.SegmentName
    """, conn)

    conn.close()

    dow_name_map = {1:'Mon', 2:'Tue', 3:'Wed', 4:'Thu', 5:'Fri', 6:'Sat', 7:'Sun'}
    dow_labels = [dow_name_map[d] for d in dow_sales['DayOfWeek'].tolist()]
    dow_values = dow_sales['avg_sales'].round(2).tolist()

    segment_labels = segment_sales['SegmentName'].tolist()
    segment_values = segment_sales['avg_sales'].round(2).tolist()

    return render_template('dashboard.html',
        active_page='dashboard',
        total_sales="{:.2f}B".format(total_sales / 1_000_000_000),
        avg_sales="{:,.0f}".format(avg_sales),
        total_stores=total_stores,
        dow_labels=dow_labels,
        dow_values=dow_values,
        segment_labels=segment_labels,
        segment_values=segment_values
    )
@app.route('/sql', methods=['GET', 'POST'])
def sql_explorer():
    columns = []
    rows = []
    error = None
    query = ''

    example_queries = [
        "SELECT * FROM store LIMIT 10;",
        "SELECT StoreType, COUNT(*) as num_stores FROM store GROUP BY StoreType;",
        "SELECT Store, AVG(Sales) as avg_sales FROM train GROUP BY Store ORDER BY avg_sales DESC LIMIT 10;"
    ]

    if request.method == 'POST':
        query = request.form.get('query', '').strip()

        if not query.lower().startswith('select'):
            error = "Only SELECT queries are allowed here, for safety — no edits or deletions."
        else:
            try:
                conn = sqlite3.connect('data/retail360.db')
                result_df = pd.read_sql(query, conn)
                conn.close()
                columns = result_df.columns.tolist()
                rows = result_df.head(200).to_dict(orient='records')
            except Exception as e:
                error = str(e)

    return render_template('sql_explorer.html',
        active_page='sql', columns=columns, rows=rows,
        error=error, query=query, example_queries=example_queries)
@app.route('/forecast', methods=['GET', 'POST'])
def forecast():
    prediction = None

    if request.method == 'POST':
        input_data = {
            'DayOfWeek': int(request.form.get('day_of_week')),
            'Promo': int(request.form.get('promo')),
            'SchoolHoliday': int(request.form.get('school_holiday')),
            'CompetitionDistance': float(request.form.get('competition_distance')),
            'Segment': int(request.form.get('segment')),
            'StateHoliday_0': 0,
            'StateHoliday_a': 0,
            'StateHoliday_b': 0,
            'StateHoliday_c': 0,
            'StoreType_a': 0,
            'StoreType_b': 0,
            'StoreType_c': 0,
            'StoreType_d': 0,
            'Assortment_a': 0,
            'Assortment_b': 0,
            'Assortment_c': 0,
        }

        state_holiday_choice = request.form.get('state_holiday')
        input_data[f'StateHoliday_{state_holiday_choice}'] = 1

        store_type_choice = request.form.get('store_type')
        input_data[f'StoreType_{store_type_choice}'] = 1

        assortment_choice = request.form.get('assortment')
        input_data[f'Assortment_{assortment_choice}'] = 1

        input_df = pd.DataFrame([input_data])
        input_df = input_df[model.feature_names_in_]

        result = model.predict(input_df)[0]
        prediction = round(result, 2)

    return render_template('forecast.html', prediction=prediction, active_page='forecast')
@app.route('/segments')
def segments():
    df = pd.read_csv('data/store_segmented.csv')
    data = df.to_dict(orient='records')
    return render_template('segments.html', stores=data, active_page='segments')
if __name__ == '__main__':
    app.run(debug=True, port=5001)
