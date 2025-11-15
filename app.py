from flask import Flask, render_template, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    """获取SQLite数据库连接"""
    conn = sqlite3.connect('data/orders.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_orders_data():
    """获取合并的订单数据"""
    conn = get_db_connection()
    orders = conn.execute('SELECT * FROM merged_orders').fetchall()
    conn.close()
    return [dict(row) for row in orders]

def get_region_summary():
    """获取地区汇总数据"""
    conn = get_db_connection()
    summary = conn.execute('SELECT * FROM region_summary').fetchall()
    conn.close()
    return [dict(row) for row in summary]

def get_last_updated():
    """获取数据库最后更新时间"""
    try:
        conn = get_db_connection()
        last_updated = conn.execute(
            'SELECT MAX(order_date) as last_date FROM merged_orders'
        ).fetchone()
        conn.close()
        return last_updated['last_date'] if last_updated and last_updated['last_date'] else '未知'
    except:
        return '未知'

@app.route('/')
def index():
    """主页面，显示合并的订单表和汇总表"""
    orders_data = get_orders_data()
    region_summary = get_region_summary()
    last_updated = get_last_updated()
    
    return render_template(
        'index.html',
        orders=orders_data,
        summary=region_summary,
        last_updated=last_updated
    )

@app.route('/api/orders')
def api_orders():
    """API端点，返回订单数据"""
    return jsonify(get_orders_data())

@app.route('/api/summary')
def api_summary():
    """API端点，返回汇总数据"""
    return jsonify(get_region_summary())

@app.route('/api/refresh')
def api_refresh():
    """API端点，刷新数据"""
    try:
        # 导入并运行数据处理脚本
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from clean_and_merge import clean_and_merge_data
        
        clean_and_merge_data()
        return jsonify({
            'status': 'success',
            'message': '数据已更新',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'更新失败: {str(e)}',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)