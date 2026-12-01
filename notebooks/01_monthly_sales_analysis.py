import pandas as pd
#读取orders订单表和items订单商品明细表
items = pd.read_csv("../data/raw/olist_order_items_dataset.csv")
orders = pd.read_csv("../data/raw/olist_orders_dataset.csv")
#将字符串转化成日期格式
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)

print(orders.head())
print(orders.dtypes)
#从日期时间中提取年月，并创建一个新的月份字段
orders["order_month"] = orders["order_purchase_timestamp"].dt.to_period("M")
print(orders[["order_purchase_timestamp", "order_month"]].head(10))
#按月份分组，计算每个月订单量
monthly_orders = orders.groupby("order_month").agg(
    订单量=("order_id", "count")
)
print(monthly_orders)
print(orders["order_purchase_timestamp"].min())
print(orders["order_purchase_timestamp"].max())
#查看2018-09的订单
sep_orders = orders[orders["order_month"] == "2018-09"]
print(sep_orders["order_status"].value_counts())
print(sep_orders["order_purchase_timestamp"].min())
print(sep_orders["order_purchase_timestamp"].max())
canceled_orders = sep_orders[sep_orders["order_status"] == "canceled"]
print(canceled_orders)
print(canceled_orders["order_purchase_timestamp"].sort_values())
#筛选出2018-09之后的订单
recent_orders = orders[
    orders["order_month"] >= pd.Period("2018-09", freq="M")
]
#to_string将表的内容完整展示出来
print(recent_orders[
    ["order_id", "order_purchase_timestamp", "order_status"]
].to_string(index=False))
#将2018-09之后的订单和订单商品明细表关联起来
result = pd.merge(
    recent_orders,
    items,
    on="order_id",
    how="left"
)

print(result[
    ["order_id", "order_status", "product_id", "price"]
].to_string(index=False))
print(result["product_id"].notnull().sum())
#筛选所有已送达的订单 并按月份分组计算已送达的订单量
monthly_delivered =orders[orders["order_status"]=="delivered"].groupby("order_month").agg(
    已送达订单量=("order_id", "count")
)
#关联月度订单表和月度已送达的订单表 计算每个月的订单送达率
monthly_result =pd.merge(
monthly_orders,
monthly_delivered,
    on="order_month",
    how="left"
)
monthly_result["订单送达率"]=(monthly_result["已送达订单量"] / monthly_result["订单量"]) * 100
print(monthly_result)
#筛选出已送达的订单
delivered_orders=orders[orders["order_status"]=="delivered"]
#关联已送达的订单和订单商品明细表
delivered_items =pd.merge(
    delivered_orders,
    items,
    on="order_id",
    how="inner"
)
print(delivered_items.shape)
print(delivered_items[["order_id", "order_status", "order_month", "product_id", "price"]].head(10))
monthly_sales =delivered_items.groupby("order_month").agg(
    已送达商品销售额=("price","sum")
)
print(monthly_sales)
#合并两表，同时计算出订单量，已送达订单量，订单送达率，已送达商品销售额，平均订单金额
monthly_result = pd.merge(
    monthly_result,
    monthly_sales,
    on="order_month",
    how="left"
)
monthly_result["平均订单金额"] = (
    monthly_result["已送达商品销售额"] /
    monthly_result["已送达订单量"]
)
#检查2018-09之后的订单状态（发现都是已取消和运输中的订单，没有已送达的）
print(orders[
    orders["order_month"] >= pd.Period("2018-09", freq="M")
]["order_status"].value_counts())
#对这两列空值填0
monthly_result[["已送达订单量", "已送达商品销售额"]] = monthly_result[
    ["已送达订单量", "已送达商品销售额"]
].fillna(0)
print(monthly_result)

monthly_result.reset_index().to_csv("../data/processed/monthly_sales_analysis.csv",index=False)

