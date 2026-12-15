import json

#读取配置
with open("config.json","r",encoding="utf-8") as f:
    cfg = json.load(f)
    
#读取测试用例
with open("data/cases.json","r",encoding="utf-8") as f:
    cases = json.load(f)
    
print("读取到的base_url是：",cfg["base_url"],"当前的timeout设置是：",cfg["timeout"])

print("\n--- 开始逐条打印用例 ---")
# 验证 S2 完成
for case in cases:
    print(case["name"])