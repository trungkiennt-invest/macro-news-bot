import feedparser
import psycopg2

# =========================
# FEEDS CẤU HÌNH THEO CHỦ ĐỀ
# =========================
FEEDS_BY_TOPIC = {
    "macro_world": [
        ("CNBC", "https://www.cnbc.com/id/100003114/device/rss/rss.html"),
        ("VnEconomy_TheGioi", "https://vneconomy.vn/kinh-te-the-gioi.rss"),
        ("Vietstock_TheGioi", "https://vietstock.vn/772/the-gioi/tai-chinh-quoc-te.rss"),
    ],
    "macro_vietnam": [
        ("VnEconomy_TinMoi", "https://vneconomy.vn/tin-moi.rss"),
        ("Vietstock_ViMo", "https://vietstock.vn/761/kinh-te/vi-mo.rss"),
        ("Vietstock_KinhTeDauTu", "https://vietstock.vn/768/kinh-te/kinh-te-dau-tu.rss"),
    ],
    "energy": [
        ("EIA_TodayInEnergy", "https://www.eia.gov/rss/todayinenergy.xml"),
        ("VnEconomy_ThiTruong", "https://vneconomy.vn/thi-truong.rss"),
    ],
    "stock_vietnam": [
        ("VnEconomy_ChungKhoan", "https://vneconomy.vn/chung-khoan.rss"),
        ("VnEconomy_DauTu", "https://vneconomy.vn/dau-tu.rss"),
    ],
    "policy": [
        ("CongBao_VanBanMoi", "https://congbao.chinhphu.vn/cac-van-ban-moi-ban-hanh.rss"),
        ("MOF_QLN_TinTuc", "https://qln.mof.gov.vn/tin-tuc-su-kien.rss"),
    ],
}

DB_URL = "postgresql://neondb_owner:npg_U13nRwMoiJgD@ep-broad-pine-a1n7g1bo-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

total_inserted = 0

for topic, feed_list in FEEDS_BY_TOPIC.items():
    print(f"\n=== TOPIC: {topic} ===")

    for source_name, feed_url in feed_list:
        print("Reading:", source_name, "|", feed_url)

        feed = feedparser.parse(feed_url)
        print("Feed title:", feed.feed.get("title"))
        print("Entries:", len(feed.entries))

        for entry in feed.entries:
            title = entry.get("title", "").strip()
            link = entry.get("link", "").strip()

            if not title or not link:
                continue

            try:
                cur.execute(
                    """
                    INSERT INTO articles (title, source, url, topic)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (url) DO NOTHING
                    """,
                    (title, source_name, link, topic)
                )

                # rowcount = 1 nếu insert mới, = 0 nếu trùng url
                total_inserted += cur.rowcount

            except Exception as e:
                print("Insert error:", e)

conn.commit()
cur.close()
conn.close()

print("\nDone")
print("Inserted rows:", total_inserted)