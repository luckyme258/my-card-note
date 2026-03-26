import json
from pathlib import Path

# 测试用 JSON
test_json = {
    "book_title": "测试书籍",
    "book_author": "测试作者",
    "cards": [
        {
            "type": "角色卡",
            "title": "测试角色",
            "summary": "这是一个测试角色",
            "key_points": ["测试点1", "测试点2"]
        }
    ]
}

# 保存路径
books_dir = Path("books")
book_path = books_dir / "测试书籍"
cards_path = book_path / "cards"

# 创建文件夹
cards_path.mkdir(parents=True, exist_ok=True)

# 保存卡片
card = test_json["cards"][0]
filename = f"{card['type']}_{card['title']}.json"
filepath = cards_path / filename

with open(filepath, 'w', encoding='utf-8') as f:
    json.dump(card, f, ensure_ascii=False, indent=2)

print(f"✅ 已保存: {filepath}")
print(f"📁 文件内容:")
with open(filepath, 'r', encoding='utf-8') as f:
    print(f.read())