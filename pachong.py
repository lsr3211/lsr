import requests
import pandas as pd
import time


URL_SCHOOL = "https://admin.zhinengdayi.com/front/enroll/findSchoolEnrollList"
URL_MAJOR = "https://admin.zhinengdayi.com/front/enroll/findMajorScoreCompareList"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": "https://zhinengdayi.com/",
    "Origin": "https://zhinengdayi.com",
    "Cookie": (
        "Hm_lvt_5da3b86d8f4fb163154ef561d3aa860b=1758798398; "
        "Hm_lpvt_5da3b86d8f4fb163154ef561d3aa860b=1758804917; "
        "HMACCOUNT=584B682C4AC910BA; "
        "wdzy_zndy_front=eeacbc1cf9d436985b439dae80a6cd8; "
        "zndyKey=%7B%22id%22%3A4991697%2C%22creator%22%3A%22liu%22%2C%22sCode%22%3A%22DAQSST%22%7D"
    )
}
#heads伪装成正常的浏览器，篡改代码的请求，模拟浏览器的请求
SCODE = "DAQSST"
FINAL_FILE = "school_scores.xlsx"



def get_valid_combos():
    resp = requests.get(URL_SCHOOL, params={"sCode": SCODE, "needPage": "false"}, headers=HEADERS, timeout=20)
    if "application/json" not in resp.headers.get("Content-Type", ""):
        raise Exception("⚠️ 获取招生组合失败，请检查 Cookie 是否有效")

    data = resp.json()
    combos = []
    for row in data.get("list", []):
        combo = {
            "cityName": row["cityName"],
            "sCode": SCODE,
            "year": row["year"],
            "scienceClass": row["scienceClass"],
            "type": row["type"],
            "batch": row["batch"]
        }
        combos.append(combo)
    return combos



def fetch_major_scores(combo):
    resp = requests.get(URL_MAJOR, params=combo, headers=HEADERS, timeout=20)
    if "application/json" not in resp.headers.get("Content-Type", ""):
        return [], []

    data = resp.json()
    rows = data.get("list", [])
    config = data.get("columnConfig", [])


    for r in rows:
        r["省份(筛选)"] = combo["cityName"]
        r["年份(筛选)"] = combo["year"]
        r["科类(筛选)"] = combo["scienceClass"]
        r["类型(筛选)"] = combo["type"]
        r["批次(筛选)"] = combo["batch"]

    return rows, config
#bs4 获取数据
#from bs4 import BeautifulSoup
#soup.BeautifulSoup(html,"html.parser")
#soup.findAll("span",attrs={"class":"title"})

def main():
    all_rows = []
    all_configs = {}

    combos = get_valid_combos()
    print(f"🎯 有效组合数: {len(combos)}")

    for i, combo in enumerate(combos, 1):
        rows, config = fetch_major_scores(combo)
        if rows:
            all_rows.extend(rows)

            for c in config:
                all_configs[c["propName"]] = c["columnName"]
            print(f"[{i}/{len(combos)}] ✅ {combo['cityName']}-{combo['year']}-{combo['scienceClass']}-{combo['batch']}: {len(rows)} 条")
        else:
            print(f"[{i}/{len(combos)}] ⚠️ {combo['cityName']}-{combo['year']}-{combo['scienceClass']}-{combo['batch']}: 无数据")

        time.sleep(0.5)

    # 保存结果
    if all_rows:
        df = pd.DataFrame(all_rows)


        rename_map = {k: v for k, v in all_configs.items()}
        df.rename(columns=rename_map, inplace=True)

        df.to_excel(FINAL_FILE, index=False)
        print(f"\n🎉 成功抓取 {len(all_rows)} 条数据 → 保存到 {FINAL_FILE}")
    else:
        print("⚠️ 没有抓到数据，请检查 Cookie 或参数")


if __name__ == "__main__":
    main()
