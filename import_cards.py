import json
import re
import hashlib
from pathlib import Path
import flet as ft
from datetime import datetime  # 使用 Python 标准库

def sanitize_filename(name):
    name = re.sub(r'[<>:"/\\|?*]', '-', name)
    name = re.sub(r'-+', '-', name)
    name = name.strip('- ').strip()
    if not name:
        name = "未命名"
    return name

def generate_card_id(card_data, book_title):
    """生成卡片唯一 ID"""
    card_type = card_data.get("type", "卡片")
    title = card_data.get("title", "未知")
    summary = card_data.get("summary", "")[:50]
    unique_str = f"{book_title}|{card_type}|{title}|{summary}"
    return hashlib.md5(unique_str.encode('utf-8')).hexdigest()[:12]

def save_card(card, book_title, book_author, cards_path):
    """保存卡片"""
    card_type = card.get("type", "卡片")
    card_title = card.get("title", "未知")
    
    safe_title = sanitize_filename(card_title)
    filename = f"{card_type}_{safe_title}.json"
    filepath = cards_path / filename
    
    # 处理重名
    counter = 1
    while filepath.exists():
        filename = f"{card_type}_{safe_title}_{counter}.json"
        filepath = cards_path / filename
        counter += 1
    
    # 添加元数据 - 使用 Python datetime
    card_id = generate_card_id(card, book_title)
    card["card_id"] = card_id
    card["source"] = {"title": book_title, "author": book_author}
    card["book_folder"] = sanitize_filename(book_title)
    card["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    card["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(card, f, ensure_ascii=False, indent=2)
    
    return filename


def main(page: ft.Page):
    page.title = "卡片导入工具"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 900
    page.window_height = 800
    page.padding = 10
    
    # 日志
    log_text = ft.Text(value="", selectable=True, size=12, font_family="monospace")
    log_view = ft.ListView(expand=True, spacing=2)
    log_view.controls.append(log_text)
    
    def add_log(msg, is_error=False):
        color = "red" if is_error else "lightgreen"
        current = log_text.value
        new_line = f'<span style="color:{color}">{msg}</span><br>'
        log_text.value = current + new_line
        log_view.scroll_to(offset=-1, duration=0)
        page.update()
    
    def import_cards(e):
        add_log("=" * 50)
        add_log("开始导入...")
        
        raw_text = text_input.value.strip()
        if not raw_text:
            add_log("❌ 请先粘贴 AI 返回的 JSON", True)
            return
        
        # 解析 JSON
        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError as err:
            add_log(f"❌ JSON 解析失败: {err}", True)
            add_log(f"   位置: 第 {err.lineno} 行, 第 {err.colno} 列", True)
            return
        
        book_title = data.get("book_title", "")
        cards = data.get("cards", [])
        book_author = data.get("book_author", "")
        
        if not book_title:
            add_log("❌ JSON 中没有 book_title 字段", True)
            return
        
        if not cards:
            add_log("⚠️ 没有找到卡片数据", True)
            return
        
        add_log(f"📖 书籍: {book_title}")
        add_log(f"📝 作者: {book_author if book_author else '未知'}")
        add_log(f"📊 卡片数量: {len(cards)}")
        
        # 创建文件夹
        books_dir = Path("books")
        folder_name = sanitize_filename(book_title)
        book_path = books_dir / folder_name
        cards_path = book_path / "cards"
        
        add_log(f"📁 目标: {cards_path}")
        
        # 创建书籍文件夹
        if not book_path.exists():
            add_log("📁 创建书籍文件夹...")
            cards_path.mkdir(parents=True, exist_ok=True)
            info = {
                "title": book_title,
                "author": book_author,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(book_path / "info.json", 'w', encoding='utf-8') as f:
                json.dump(info, f, ensure_ascii=False, indent=2)
            add_log("✅ 书籍文件夹已创建")
        else:
            add_log("✅ 书籍文件夹已存在")
            cards_path.mkdir(parents=True, exist_ok=True)
        
        # 统计
        new_count = 0
        saved_files = []
        
        # 处理每张卡片
        for i, card in enumerate(cards):
            card_type = card.get("type", "卡片")
            card_title = card.get("title", "未知")
            add_log(f"  [{i+1}/{len(cards)}] 处理中: {card_type} - {card_title}")
            
            try:
                filename = save_card(card, book_title, book_author, cards_path)
                new_count += 1
                saved_files.append(filename)
                add_log(f"      ✅ 已保存: {filename}")
            except Exception as err:
                add_log(f"      ❌ 保存失败: {err}", True)
            
            # 强制刷新界面
            page.update()
        
        # 更新 info.json
        info_path = book_path / "info.json"
        if info_path.exists():
            with open(info_path, 'r', encoding='utf-8') as f:
                info = json.load(f)
        else:
            info = {"title": book_title, "author": book_author, "imported_at": []}
        
        if "imported_at" not in info:
            info["imported_at"] = []
        info["imported_at"].append({
            "new": new_count,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
        
        if book_author and not info.get("author"):
            info["author"] = book_author
        
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=2)
        
        add_log("")
        add_log(f"✅ 导入完成！")
        add_log(f"   📝 新增: {new_count} 张卡片")
        add_log(f"📁 位置: {cards_path}")
        
        if saved_files:
            add_log(f"\n📋 新增文件:")
            for fname in saved_files[:5]:
                add_log(f"   - {fname}")
            if len(saved_files) > 5:
                add_log(f"   ... 共 {len(saved_files)} 个文件")
        
        # 清空输入框
        text_input.value = ""
        page.update()
    
    def create_book(e):
        def do_create(dialog_e):
            book_name = book_input.value
            if not book_name:
                return
            
            books_dir = Path("books")
            folder_name = sanitize_filename(book_name)
            book_path = books_dir / folder_name
            cards_path = book_path / "cards"
            
            if book_path.exists():
                add_log(f"❌ 书籍已存在: {book_name}", True)
                page.close_dialog()
                return
            
            cards_path.mkdir(parents=True)
            info = {
                "title": book_name,
                "author": "",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(book_path / "info.json", 'w', encoding='utf-8') as f:
                json.dump(info, f, ensure_ascii=False, indent=2)
            
            add_log(f"✅ 已创建书籍: {book_name}")
            page.close_dialog()
            page.update()
        
        book_input = ft.TextField(label="书名", autofocus=True)
        page.dialog = ft.AlertDialog(
            title=ft.Text("创建书籍"),
            content=book_input,
            actions=[
                ft.TextButton("取消", on_click=lambda e: page.close_dialog()),
                ft.TextButton("创建", on_click=do_create),
            ],
        )
        page.dialog.open = True
        page.update()
    
    # 界面
    text_input = ft.TextField(
        label="粘贴 AI 返回的 JSON",
        multiline=True,
        min_lines=15,
        border=ft.InputBorder.OUTLINE,
        hint_text='{\n  "book_title": "书名",\n  "book_author": "作者",\n  "cards": [...]\n}',
        expand=True,
    )
    
    button_row = ft.Row([
        ft.ElevatedButton("📥 导入", on_click=import_cards, icon=ft.icons.UPLOAD),
        ft.ElevatedButton("📁 创建书籍", on_click=create_book, icon=ft.icons.CREATE_NEW_FOLDER),
        ft.ElevatedButton("🗑️ 清空", on_click=lambda e: (text_input.clear(), setattr(log_text, 'value', ''), page.update())),
    ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    
    log_container = ft.Container(
        content=log_view,
        padding=10,
        bgcolor=ft.colors.GREY_900,
        border_radius=5,
        height=250,
    )
    
    page.add(
        ft.Column([
            ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Text("📖 使用说明", weight=ft.FontWeight.BOLD),
                        ft.Text("1. 把文本发给 AI，使用 prompt.txt 中的模板"),
                        ft.Text("2. 复制 AI 返回的 JSON"),
                        ft.Text("3. 粘贴到下方，点击「导入」"),
                        ft.Text("📁 命名规范: {类型}_{标题}.json (如: 角色卡_Grey.json)"),
                    ], spacing=5),
                    padding=10,
                ),
            ),
            text_input,
            button_row,
            ft.Text("📋 导入日志", weight=ft.FontWeight.BOLD),
            log_container,
        ], spacing=10, expand=True),
    )
    
    add_log("就绪，等待导入...")

if __name__ == "__main__":
    ft.app(target=main)