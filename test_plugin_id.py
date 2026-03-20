import re

# 测试插件ID格式
plugin_ids = [
    "history_sujiao_v1.0.0",
    "science_sujiao_v1.0.0",
    "test_plugin_v1.0.0",
]

patterns = [
    r'^[a-z_]+_[a-z0-9]+_v[0-9]+(?:\\\\.[0-9]+)*$',  # 当前代码中的模式
    r'^[a-z_]+_[a-z0-9]+_v[0-9]+(?:\\.[0-9]+)*$',   # 修正后的模式
    r'^[a-z_]+_[a-z0-9]+_v[0-9]+(?:\.[0-9]+)*$',    # 正确的模式
]

print("插件ID格式验证测试")
print("="*50)

for i, pattern in enumerate(patterns):
    print(f"\n模式 {i+1}: {repr(pattern)}")
    print(f"实际字符: {list(pattern)}")
    
    for plugin_id in plugin_ids:
        match = re.match(pattern, plugin_id)
        print(f"  {plugin_id}: {'✓ 匹配' if match else '✗ 不匹配'}")
        
        if match:
            print(f"    匹配文本: {match.group()}")
            print(f"    组: {match.groups()}")