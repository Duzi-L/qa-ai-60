import json
import os

def generate_report():
    # 1. 读取结构化结果
    json_path = "reports/result.json"
    if not os.path.exists(json_path):
        print("找不到 result.json，请先运行 pytest！")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        results = json.load(f)

    # 2. 拼接 HTML 头部和表格表头
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>测试报告</title>
        <style>
            table { border-collapse: collapse; width: 100%; font-family: Arial, sans-serif; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #4CAF50; color: white; }
            /* 失败行的背景色 */
            .failed { background-color: #FFC7CE; }
            .passed { background-color: #C6EFCE; }
        </style>
    </head>
    <body>
        <h2>自动化测试报告</h2>
        <table>
            <tr>
                <th>用例名称</th>
                <th>状态</th>
                <th>耗时 (秒)</th>
                <th>错误信息</th>
            </tr>
    """

    # 3. 遍历结果，拼接每一行
    for res in results:
        # S3 核心逻辑：根据 passed 决定 CSS 类名
        status_text = "PASS" if res["passed"] else "FAIL"
        row_class = "passed" if res["passed"] else "failed"
        
        # 如果是失败，需要把 error 展示出来
        error_text = res["error"] if res["error"] else "-"
        
        # 拼接 tr 和 td
        html_content += f"""
            <tr class="{row_class}">
                <td>{res['name']}</td>
                <td>{status_text}</td>
                <td>{res['duration']}</td>
                <td>{error_text}</td>
            </tr>
        """

    # 4. 拼接尾部
    html_content += """
        </table>
    </body>
    </html>
    """

    # 5. 保存为 HTML 文件
    report_path = "reports/report.html"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"✅ 报告已生成，请去浏览器打开：{os.path.abspath(report_path)}")

if __name__ == "__main__":
    generate_report()