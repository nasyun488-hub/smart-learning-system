import re

# 从文件读取的模式（实际代码）
plugin_pattern = r"^[a-z_]+_[a-z0-9]+_v[0-9]+(?:\.[0-9]+)*$"
version_pattern = r"^[0-9]+\.[0-9]+\.[0-9]+$"

print("更新后的模式测试")
print("="*50)

print(f"\n插件ID模式: {repr(plugin_pattern)}")
print(f"  实际字符串: {plugin_pattern}")

# 测试插件ID
test_cases = [
    ("history_sujiao_v1.0.0", True),
    ("science_sujiao_v1.0.0", True),
    ("test_plugin_v1.0.0", True),
    ("math_sujiao_v1.2.3", True),
    ("english_sujiao_v2.1.0", True),
    ("invalid_id", False),
    ("history_sujiao_v1", False),  # 缺少次要版本号
    ("History_sujiao_v1.0.0", False),  # 大写字母
]

for pid, expected in test_cases:
    match = re.match(plugin_pattern, pid) is not None
    status = "✓" if match == expected else "✗"
    print(f"  {status} {pid}: {'匹配' if match else '不匹配'} (期望: {'匹配' if expected else '不匹配'})")

print(f"\n版本号模式: {repr(version_pattern)}")
print(f"  实际字符串: {version_pattern}")

# 测试版本号
version_cases = [
    ("1.0.0", True),
    ("2.1.0", True),
    ("1.2.3", True),
    ("0.0.1", True),
    ("1.0", False),
    ("1.0.0.0", False),
    ("v1.0.0", False),
    ("1.a.0", False),
]

for v, expected in version_cases:
    match = re.match(version_pattern, v) is not None
    status = "✓" if match == expected else "✗"
    print(f"  {status} {v}: {'匹配' if match else '不匹配'} (期望: {'匹配' if expected else '不匹配'})")

# 测试插件注册
print("\n\n测试插件注册流程:")
from src.plugin_framework.descriptor_validator import PluginDescriptorValidator

validator = PluginDescriptorValidator()
try:
    result = validator.validate_descriptor_data({
        "plugin_id": "history_sujiao_v1.0.0",
        "subject_name": "历史",
        "version": "1.0.0",
        "entry_point": "history_plugin.HistoryPlugin",
        "supported_grades": ["三年级", "四年级"]
    })
    print(f"✓ 插件验证成功: {result['plugin_id']}")
except Exception as e:
    print(f"✗ 插件验证失败: {e}")