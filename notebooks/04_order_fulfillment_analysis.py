import pandas as pd

orders = pd.read_csv("../data/raw/olist_orders_dataset.csv")

print(orders.shape)
print(orders.columns.tolist())
print(orders.dtypes)
print(orders.isnull().sum())

time_columns = [
    "order_purchase_timestamp",#购买时间
    "order_approved_at",#订单审核通过时间
    "order_delivered_carrier_date",#交给承运商时间
    "order_delivered_customer_date",#实际收获时间
    "order_estimated_delivery_date"#预计送达时间
]
for col in time_columns:#依次取出列表中的每一个字段
    orders[col] = pd.to_datetime(orders[col])#将每一个字段都转换成日期格式
print(orders[time_columns].dtypes)

delivered_orders = orders[
    orders["order_status"] == "delivered"
]
print(delivered_orders.shape)

delivered_orders["发货时长"]=delivered_orders["order_delivered_carrier_date"]-delivered_orders["order_purchase_timestamp"]
print(delivered_orders["发货时长"].describe())#查看平均数，中位数等一系列指标
print((delivered_orders["发货时长"] < pd.Timedelta(0)).sum())

print(
    delivered_orders.loc[
        delivered_orders["发货时长"] < pd.Timedelta(0),#取发货时长小于0的所有行
        [
            "order_purchase_timestamp",
            "order_delivered_carrier_date",
            "发货时长"
        ]
    ].head(10)
)
#筛选有效订单
valid_shipping = delivered_orders[
    delivered_orders["发货时长"] >= pd.Timedelta(0)
]
print(valid_shipping.shape)
print(valid_shipping["发货时长"].describe())

valid_shipping["配送时长"]=valid_shipping["order_delivered_customer_date"]-valid_shipping["order_delivered_carrier_date"]
print(valid_shipping["配送时长"].describe())
print((valid_shipping["配送时长"] < pd.Timedelta(0)).sum())

valid_delivery = valid_shipping[
    valid_shipping["配送时长"] >= pd.Timedelta(0)
]
print(valid_delivery.shape)
print(valid_delivery["配送时长"].describe())
#结果大于0，代表实际送达时间晚于预计送达时间
valid_delivery["延迟时长"] = (
    valid_delivery["order_delivered_customer_date"]
    - valid_delivery["order_estimated_delivery_date"]
)
print((valid_delivery["延迟时长"] > pd.Timedelta(0)).sum())
print(valid_delivery["延迟时长"].count())
#查看延迟订单
late_orders = valid_delivery[
    valid_delivery["延迟时长"] > pd.Timedelta(0)
]
print(late_orders["延迟时长"].describe())

valid_delivery = valid_delivery.copy()
valid_delivery["下单月份"] = (valid_delivery["order_purchase_timestamp"].dt.to_period("M"))
#新增列“是否延迟”
valid_delivery["是否延迟"] = (valid_delivery["延迟时长"] > pd.Timedelta(0))
print(valid_delivery[["下单月份", "是否延迟"]].head())

monthly_delay = valid_delivery.groupby("下单月份").agg(
    订单量=("order_id", "count"),
    延迟订单量=("是否延迟", "sum"),
    延迟率=("是否延迟", "mean")
)
monthly_delay["延迟率"] = monthly_delay["延迟率"] * 100
print(monthly_delay)

monthly_delay.to_csv(
    "../data/processed/monthly_delay_analysis.csv",
    encoding="utf-8-sig"
)