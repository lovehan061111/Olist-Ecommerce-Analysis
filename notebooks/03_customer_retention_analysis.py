import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

orders = pd.read_csv("../data/raw/olist_orders_dataset.csv")
customers = pd.read_csv("../data/raw/olist_customers_dataset.csv")
#列出customers表有哪些字段
print(customers.columns.tolist())
print("customer_id 数量：", customers["customer_id"].nunique())
print("customer_unique_id 数量：", customers["customer_unique_id"].nunique())

print(orders.shape)
print("订单 ID 数量：", orders["order_id"].nunique())
print("客户 ID 数量：", orders["customer_id"].nunique())
#关联订单表和客户表
orders_customers=pd.merge(
    orders,
    customers,
    on="customer_id",
    how="left"
)
print(orders_customers.shape)
print("客户唯一 ID 缺失数量：", orders_customers["customer_unique_id"].isnull().sum())
print("订单 ID 去重数量：", orders_customers["order_id"].nunique())
#筛选出已送达的订单
delivered_orders_customers=orders_customers[orders_customers["order_status"]=="delivered"]
print(delivered_orders_customers.shape)
print("已送达订单数：", delivered_orders_customers["order_id"].nunique())
print("实际客户数：", delivered_orders_customers["customer_unique_id"].nunique())
#按唯一真实客户id分类，计算每个客户下过几次订单
customer_orders=delivered_orders_customers.groupby("customer_unique_id").agg(
    订单次数=("order_id","count")
)
print(customer_orders.head(10))
print(customer_orders.shape)
#筛选复购用户
repeat_customers=customer_orders[customer_orders["订单次数"]>1]
print(repeat_customers.shape)
#len统计的是所有行数（区别：count统计的是非空值的行数）
repeat_customer_count = len(repeat_customers)#计算复购用户数
total_customer_count = len(customer_orders)
repeat_rate = repeat_customer_count / total_customer_count * 100
print("复购客户数：", repeat_customer_count)
print("已购买客户数：", total_customer_count)
print("客户复购率：", round(repeat_rate, 2), "%")

delivered_orders_customers["order_purchase_timestamp"] = pd.to_datetime(
    delivered_orders_customers["order_purchase_timestamp"]
)
delivered_orders_customers["购买月份"]=delivered_orders_customers["order_purchase_timestamp"].dt.to_period("M")
print(delivered_orders_customers[["order_purchase_timestamp", "购买月份"]].head())
print(delivered_orders_customers["order_purchase_timestamp"].dtype)
#按客户唯一id分类，计算每个用户的首次购买月份
customer_cohort=delivered_orders_customers.groupby("customer_unique_id").agg(
    首次购买月份=("购买月份","min")
)
print(customer_cohort.head(10))
print(customer_cohort.shape)

cohort_orders=pd.merge(
delivered_orders_customers,
customer_cohort,
    on="customer_unique_id",
    how="left"
)
print(cohort_orders.shape)
print(cohort_orders[[
    "customer_unique_id",
    "购买月份",
    "首次购买月份"
]].head(10))
print(cohort_orders["购买月份"].dtype)
print(cohort_orders["首次购买月份"].dtype)
#.astype(int)转换成整数型
cohort_orders["月份差"] = (cohort_orders["购买月份"].astype(int)- cohort_orders["首次购买月份"].astype(int))
print(cohort_orders[[
    "购买月份",
    "首次购买月份",
    "月份差"
]].head(10))
#当这三列的数据完全相同，被判定为重复记录，删除多余的只留下一条
cohort_data = cohort_orders.drop_duplicates(
    subset=["customer_unique_id", "首次购买月份", "月份差"]#subset指定判断重复的依据列
)
print(cohort_data.shape)
#制成透视表
cohort_counts = cohort_data.pivot_table(
    index="首次购买月份",#设置行索引
    columns="月份差",#设置列
    values="customer_unique_id",#要统计的字段
    aggfunc="count"#统计方式
)
print(cohort_counts)
print(cohort_counts.iloc[:, 0])#打印所有行和第0列
#计算留存率，divide即除法 相当于/
cohort_retention = cohort_counts.divide(
    cohort_counts.iloc[:, 0],#选取所有行的第0列
    axis=0#按照行的方向进行匹配，让每一行都除以自己对应的第0列数值（axis=1反之对应列）
) * 100
print(cohort_retention)

cohort_retention = cohort_retention.round(2)#保留两位小数
print(cohort_retention)

# 查看后续月份留存率的数据分布
later_retention = cohort_retention.iloc[:, 1:]
print("最大值：", later_retention.max().max())
print("最小值：", later_retention.min().min())
print("中位数：", later_retention.stack().median())
print("90%分位数：", later_retention.stack().quantile(0.9))
print("95%分位数：", later_retention.stack().quantile(0.95))
# 根据后续月份留存率的95%分位数（0.555%），设置颜色上限为0.6%
plt.figure(figsize=(16, 10))
sns.heatmap(
    cohort_retention.iloc[:, 1:],
    annot=True,#在每个方格里显示具体数值（False即不显示数值，只显示颜色）
    fmt=".2f",#保留小数点后两位
    cmap="Blues",
    vmin=0,
    vmax=0.6
)
plt.title("Olist Customer Retention After First Purchase", fontsize=16)#标题名称
plt.xlabel("Months Since First Purchase")#横坐标
plt.ylabel("First Purchase Month")#纵坐标
plt.show()
#合并数据
first_month_analysis = pd.concat(
    [
        cohort_counts.iloc[:, 0].rename("首购客户数"),#提取所有行的第0列，将这一列命名为首购客户数
        cohort_retention.iloc[:, 1].rename("次月留存率")#提取所有行的第1列，将这一列命名为次月留存率
    ],
    axis=1#将这两份数据左右拼接（axis=0即上下拼接）
)
first_month_analysis["次月复购客户数"] = (
    cohort_counts.iloc[:, 1]
)
#缺失2016-11数据，不能把2016-10次月留存率直接填为0
first_month_analysis.loc[
    ["2016-09", "2018-08"], "次月留存率"#.loc[行标签, 列标签]（区分：.iloc[行位置, 列位置]，行和列的位置是从0开始的）
] = 0
print(first_month_analysis)

print("首购月份对应的客户数量矩阵：")
print(cohort_counts.loc[
    ["2016-09", "2016-10", "2018-08"]#没有指定列标签，所以返回的是所有列
])
print("对应的留存率矩阵：")
print(cohort_retention.loc[
    ["2016-09", "2016-10", "2018-08"]
])

first_month_analysis.to_csv(
    "../data/processed/customer_retention_analysis.csv",
    encoding="utf-8-sig"
)