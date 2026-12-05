# -*- coding: utf-8 -*-
"""测试数据生成器

只依赖标准库，内网可直接运行。
"""
import argparse
import csv
import os
import random

SURNAMES = ["张", "李", "王", "赵", "刘", "陈", "杨", "黄"]
GIVEN = ["伟", "芳", "娜", "敏", "静", "磊", "洋", "强"]
DEPTS = ["研发", "测试", "运维", "产品"]
ORDER_STATUS = ["PAID", "UNPAID", "CANCEL", "REFUND"]


def gen_users(n, seed=42):
    random.seed(seed)
    rows = []
    for i in range(1, n + 1):
        name = random.choice(SURNAMES) + random.choice(GIVEN)
        rows.append({
            "USER_ID": i,
            "USER_NAME": name,
            "DEPT": random.choice(DEPTS),
            "STATUS": random.choice([0, 1]),
        })
    return rows


def gen_orders(n, user_count, seed=42):
    random.seed(seed + 1)
    rows = []
    for i in range(1, n + 1):
        # 故意包含边界值：0 元、超大金额、负数（用于异常校验）
        amount = random.choice([
            round(random.uniform(1, 5000), 2),
            0.00,
            999999.99,
            -1.00,
        ])
        rows.append({
            "ORDER_ID": i,
            "USER_ID": random.randint(1, max(user_count, 1)),
            "AMOUNT": amount,
            "STATUS": random.choice(ORDER_STATUS),
        })
    return rows


def gen_texts(n, out_dir):
    """生成不同长度的文本，用于文档上传/切分测试"""
    os.makedirs(out_dir, exist_ok=True)
    lengths = [0, 1, 100, 500, 2000, 10000, 50000]
    paths = []
    for i in range(n):
        size = lengths[i % len(lengths)]
        content = "设备检修规程。" * (size // 7 + 1)
        p = os.path.join(out_dir, "doc_%03d_%d.txt" % (i + 1, size))
        with open(p, "w", encoding="utf-8") as f:
            f.write(content[:size] if size else "")
        paths.append(p)
    return paths


def write_csv(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--users", type=int, default=100)
    parser.add_argument("--orders", type=int, default=500)
    parser.add_argument("--texts", type=int, default=0)
    parser.add_argument("--out", default="./output")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    users = gen_users(args.users, args.seed)
    write_csv(users, os.path.join(args.out, "users.csv"))
    print("users:", len(users))

    orders = gen_orders(args.orders, len(users), args.seed)
    write_csv(orders, os.path.join(args.out, "orders.csv"))
    print("orders:", len(orders))

    if args.texts:
        paths = gen_texts(args.texts, os.path.join(args.out, "texts"))
        print("texts:", len(paths))


if __name__ == "__main__":
    main()
