import pandas as pd
import sqlite3
import os

def clean_and_merge_data():
    # 转换汇率
    conversion_rates = {
        'USD': 6.9,
        'EUR': 7.5,
        'CNY': 1.0,
        'JPY': 0.05
    }
    
    # 读取数据文件
    orders_df = pd.read_csv('data/orders.txt')
    customers_df = pd.read_csv('data/customers.txt')
    
    # 清理订单数据中的重复项
    orders_df = orders_df.drop_duplicates()
    
    # 将所有金额转换为CNY并存储在新列中
    orders_df['amount_cny'] = orders_df.apply(
        lambda row: row['amount'] * conversion_rates.get(row['currency'], 1.0), 
        axis=1
    )
    
    # 基于customer_id连接订单数据和客户数据
    merged_df = pd.merge(orders_df, customers_df, on='customer_id', how='inner')
    
    # 创建SQLite数据库连接
    conn = sqlite3.connect('data/orders.db')
    cursor = conn.cursor()
    
    # 清除旧表（如果存在）
    cursor.execute("DROP TABLE IF EXISTS merged_orders")
    cursor.execute("DROP TABLE IF EXISTS region_summary")
    
    # 将合并的数据写入SQLite数据库
    merged_df.to_sql('merged_orders', conn, index=False)
    
    # 创建汇总表：按地区计算平均amount_cny
    region_summary = merged_df.groupby('region')['amount_cny'].mean().reset_index()
    region_summary.to_sql('region_summary', conn, index=False)
    
    # 提交更改并关闭连接
    conn.commit()
    conn.close()
    
    print(f"数据处理完成！")
    print(f"合并的订单数据：{len(merged_df)} 条记录")
    print(f"地区汇总表：{len(region_summary)} 条记录")
    return merged_df, region_summary

if __name__ == "__main__":
    clean_and_merge_data()