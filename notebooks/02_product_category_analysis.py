import pandas as pd
orders = pd.read_csv("../data/raw/olist_orders_dataset.csv")
order_items=pd.read_csv("../data/raw/olist_order_items_dataset.csv")
products = pd.read_csv("../data/raw/olist_products_dataset.csv")
#检查有几列几行
print(products.shape)
print(products.head())
#检查空值情况
print(products["product_category_name"].isnull().sum())
#计算每个商品类别有多少条商品记录
category_count = products.groupby("product_category_name").agg(
    商品记录=("product_id", "count")
)
print(category_count)

print(order_items.shape)
print(order_items.head())

delivered_orders = orders[orders["order_status"] == "delivered"]
print(delivered_orders.shape)
#关联已送达的订单表和订单商品信息表
delivered_items = pd.merge(
    delivered_orders,
    order_items,
    on="order_id",
    how="inner"
)
print(delivered_items.shape)
print(delivered_items.head())
#关联已送达的订单商品明细表和产品类别表
delivered_items = pd.merge(
    delivered_items,
    products,
    on="product_id",
    how="left"
)
print(delivered_items.shape)
print(delivered_items.head())
print(delivered_items["product_category_name"].isnull().sum())
print(delivered_items["product_id"].isnull().sum())
#按商品类别分组，计算各个指标
category_sales = delivered_items.groupby("product_category_name").agg(
    总销量=("product_id", "count"),
    总销售额=("price","sum"),
    平均商品单价=("price", "mean")
).sort_values("总销售额", ascending=False)
category_sales["销售额贡献率"] = (
    category_sales["总销售额"] / 13221498.11 * 100
)
print(category_sales)
#计算已送达的商品明细表中，商品类别缺失的商品价格总和是多少
print(delivered_items[delivered_items["product_category_name"].isnull()].price.sum())
#计算所有已送达商品的销售额总和
print(delivered_items["price"].sum())
#.cumsum()累计求和
category_sales["累计贡献率"] = category_sales["销售额贡献率"].cumsum()
print(category_sales)
print(category_sales[category_sales["累计贡献率"] >= 80])
print(category_sales[category_sales["累计贡献率"] >= 80].head(1))
#按总销量降序排名
sales_volume_rank=category_sales.sort_values(
    by="总销量",
    ascending=False
)
print(sales_volume_rank)
#按总销售额降序排名
sales_amount_rank= category_sales.sort_values(
    by="总销售额",
    ascending=False
)
print(sales_amount_rank)
#计算并新增列“销量排名”“销售额排名”
category_sales["销量排名"]=category_sales["总销量"].rank(
    ascending=False
)
category_sales["销售额排名"]=category_sales["总销售额"].rank(
    ascending=False
)
#比较销量排名和销售额排名的差异
category_sales["排名差异"]=category_sales["销量排名"]-category_sales["销售额排名"]
#.abs()取排名差异的绝对值
category_sales["排名差异绝对值"] = category_sales["排名差异"].abs()

rank_diff = category_sales.sort_values(
    by="排名差异绝对值",
    ascending=False
)
print(rank_diff.head(10))
print(rank_diff[[
    "总销量",
    "总销售额",
    "平均商品单价",
    "销量排名",
    "销售额排名",
    "排名差异"
]].head(10).to_string())

category_sales.to_csv(
    "../data/processed/product_category_analysis.csv",
    encoding="utf-8-sig"
)