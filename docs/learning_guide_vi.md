# Hướng dẫn Thơ thực hành | Project 03
Mục tiêu: kết hợp kinh nghiệm SQL, Data Warehouse, Power BI với domain Fashion Retail & E-commerce, sát JD House of Rechic. Dự án cá nhân giả lập, không phải thành tích ở doanh nghiệp thật.

## Buổi 1 (2h) — Business/KPI
Đọc business_case.md, data_dictionary.md, kpi_definitions.md; phân biệt Sales Channel (Online/In-store) và Marketing Channel (Google/Meta/TikTok/Email/Organic/Walk-in). Tính tay: 10 sản phẩm giá $100, discount $100, refund $90, cost $40/unit, 1 sản phẩm trả lại → gross $1,000, net $810, net COGS $360, GP $450, margin 55.56%. Nếu opening 30 units, receipt 20, net sold 9 thì ending 41 và sell-through 18%. GMROI nếu avg stock cost $1,000 = 0.45x cho kỳ đó.

## Buổi 2 (3h) — GitHub + SQL
1. Giải nén ZIP, tạo repo mới ecommerce-retail-marketing-analytics trên thodoan0208, upload nội dung folder thay vì ZIP. Có thể dùng GitHub Desktop nếu upload nhiều folder.
2. Mở Colab notebook 01 từ Upload, Run all; upload ZIP khi được hỏi. Có thể chạy local từ root bằng README commands.
3. Đọc schema, v_orders và v_sales_lines; phân biệt order header và order line; đọc từng grain.
4. Đọc v_marketing_daily: aggregate trước khi join; đọc 20 tests. Hiểu đối soát tồn kho opening + receipt − sold + returns = closing.
5. Bài tập Middle: top 10 SKU doanh thu theo cửa hàng; Senior: thêm monthly rolling stock turn trên cùng date window.

## Buổi 3 (3h) — Sales, Profit, Inventory
Chạy notebooks 02 và 03. Kiểm tra gross→net→profit, distinct orders, Jan–Nov YoY. Đọc product_performance.csv: kiểm tra average inventory là tổng daily snapshot rồi mới average, không average mọi row. So sánh SKU-056/001 với SKU-058/002: high stockout vs low ROS. Hãy giải thích stock turn cao có thể do thiếu hàng. Bài tập: phân tích tháng 11 theo store × SKU, chọn một đề xuất replenishment/markdown và guardrails.

## Buổi 4 (2h) — RFM + Marketing
Chạy notebook 04. Giải thích first-observed buyer vs true acquisition; ROAS vs MER; CAC media-only vs fully loaded. Đọc RFM NTILE và tie-breaker; nêu vì sao không dùng nhãn "at risk" như model churn đã kiểm chứng. Đề xuất randomized CRM win-back với holdout và incremental gross profit.

## Buổi 5 (3–4h) — Power BI
Import 4 processed tables và dimensions theo powerbi/dashboard_spec.md. Thiết lập Date, Product, Store, Customer, Campaign, quan hệ one-to-many; RFM disconnected. Tạo DAX từng measure. Dựng 6 pages theo spec; kiểm tra executive_kpis.csv, comparable_ytd.csv, từng SKU và marketing. Country chỉ Vietnam; không tạo slicer giả nhiều quốc gia. Chụp screenshot sau khi hoàn thành PBIX trên máy riêng; Python previews chỉ minh họa.

## Buổi 6 (1–2h) — Portfolio & Interview
Đưa README, diagrams, notebooks, CSV, test log lên GitHub. Trình bày 90 giây: "I built a simulated omnichannel fashion retail warehouse, reconciled order line and inventory movements, defined sell-through, ROS, stock turn and GMROI, and analyzed customer segments and media efficiency. I proposed controlled inventory and CRM experiments without claiming causal impact."
Mock interview: What is the fact grain? Why not sum inventory over days? How is net COGS affected by returns? Why do sell-through and stock turn differ? How would you handle late returns and multi-touch attribution? How would you explain a high GMROI but frequent stockouts? How would you validate Power BI measures?
