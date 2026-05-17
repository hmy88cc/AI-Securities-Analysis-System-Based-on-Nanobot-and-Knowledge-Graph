#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识图谱数据构建脚本
从Tushare获取股票数据并导入到Neo4j
参考第二个项目的python_to_neo4j.ipynb逻辑
"""
import json
import sys
from pathlib import Path

try:
    import tushare as ts
except ImportError:
    print("未安装tushare库，请执行: pip install tushare -i https://pypi.tuna.tsinghua.edu.cn/simple")
    sys.exit(1)

try:
    from neo4j import GraphDatabase
except ImportError:
    print("未安装neo4j库，请执行: pip install neo4j -i https://pypi.tuna.tsinghua.edu.cn/simple")
    sys.exit(1)

TUSHARE_TOKEN = ""
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "neo4j"

def get_neo4j_driver(uri=None, user=None, password=None):
    return GraphDatabase.driver(uri or NEO4J_URI, auth=(user or NEO4J_USER, password or NEO4J_PASSWORD))

def init_stock_data(driver, tushare_token):
    ts.set_token(tushare_token)
    pro = ts.pro_api()

    print("正在获取股票基本信息...")
    stock_basic = pro.stock_basic(exchange='', list_status='L', fields='ts_code,name,industry,list_date')

    print("正在获取股东数据...")
    holders_data = []
    for i, row in stock_basic.iterrows():
        try:
            holder = pro.top10_holders(ts_code=row['ts_code'], start_date='20230101', end_date='20231231')
            if not holder.empty:
                for _, hrow in holder.iterrows():
                    holders_data.append({
                        'ts_code': row['ts_code'],
                        'name': row['name'],
                        'holder_name': hrow['holder_name'],
                        'hold_ratio': hrow.get('hold_ratio', 0)
                    })
            if i % 50 == 0:
                print(f"  已处理 {i}/{len(stock_basic)} 只股票")
        except Exception as e:
            print(f"  获取 {row['ts_code']} 股东数据失败: {e}")
            continue

    print("正在获取概念板块数据...")
    try:
        concept_list = pro.concept_detail(fields='id,name,src')
    except Exception as e:
        print(f"  获取概念列表失败: {e}")
        concept_list = None

    return stock_basic, holders_data, concept_list

def import_to_neo4j(driver, stock_basic, holders_data, concept_list):
    with driver.session() as session:
        print("正在创建股票节点...")
        for _, row in stock_basic.iterrows():
            session.run(
                "MERGE (s:Stock {ts_code: $ts_code}) "
                "SET s.name = $name, s.industry = $industry, s.list_date = $list_date",
                ts_code=row['ts_code'], name=row['name'],
                industry=row.get('industry', ''), list_date=row.get('list_date', '')
            )

        print("正在创建股东关系...")
        for item in holders_data:
            session.run(
                "MERGE (h:Holder {holder_name: $holder_name}) "
                "MERGE (s:Stock {ts_code: $ts_code}) "
                "MERGE (h)-[r:参股]->(s) "
                "SET r.hold_ratio = $hold_ratio",
                holder_name=item['holder_name'], ts_code=item['ts_code'],
                hold_ratio=item.get('hold_ratio', 0)
            )

        if concept_list is not None and not concept_list.empty:
            print("正在创建概念关系...")
            for _, crow in concept_list.iterrows():
                try:
                    concept_stocks = pro.concept_detail(id=crow['id'], fields='ts_code,name')
                    if not concept_stocks.empty:
                        session.run(
                            "MERGE (c:Concept {concept_name: $concept_name}) "
                            "SET c.src = $src",
                            concept_name=crow['name'], src=crow.get('src', '')
                        )
                        for _, srow in concept_stocks.iterrows():
                            session.run(
                                "MATCH (s:Stock {ts_code: $ts_code}) "
                                "MATCH (c:Concept {concept_name: $concept_name}) "
                                "MERGE (s)-[:概念属于]->(c)",
                                ts_code=srow['ts_code'], concept_name=crow['name']
                            )
                except Exception as e:
                    print(f"  处理概念 {crow['name']} 失败: {e}")
                    continue

        print("图谱数据导入完成！")

def main():
    config_path = Path(__file__).parent.parent.parent / "config.json"
    config = {}
    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

    tushare_token = config.get("tushare", {}).get("token", TUSHARE_TOKEN)
    neo4j_uri = config.get("neo4j", {}).get("uri", NEO4J_URI)
    neo4j_user = config.get("neo4j", {}).get("user", NEO4J_USER)
    neo4j_password = config.get("neo4j", {}).get("password", NEO4J_PASSWORD)

    if not tushare_token:
        print("错误: 请在config.json中配置tushare.token")
        sys.exit(1)

    driver = get_neo4j_driver(neo4j_uri, neo4j_user, neo4j_password)

    try:
        stock_basic, holders_data, concept_list = init_stock_data(driver, tushare_token)
        import_to_neo4j(driver, stock_basic, holders_data, concept_list)
    finally:
        driver.close()

if __name__ == "__main__":
    main()
