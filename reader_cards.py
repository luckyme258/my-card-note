import json
from pathlib import Path
import flet as ft

def load_all_cards():
    """加载所有书籍的所有卡片"""
    all_cards = []
    books_dir = Path("books")
    
    if not books_dir.exists():
        return all_cards
    
    for book_path in books_dir.iterdir():
        if not book_path.is_dir():
            continue
        
        cards_path = book_path / "cards"
        if not cards_path.exists():
            continue
        
        # 读取书名
        info_path = book_path / "info.json"
        book_title = book_path.name
        if info_path.exists():
            with open(info_path, 'r', encoding='utf-8') as f:
                info = json.load(f)
                book_title = info.get("title", book_path.name)
        
        # 加载卡片
        for card_file in cards_path.glob("*.json"):
            with open(card_file, 'r', encoding='utf-8') as f:
                card_data = json.load(f)
                card_data["_book_title"] = book_title
                all_cards.append(card_data)
    
    return all_cards


def load_books_grouped():
    """按书籍分组加载卡片"""
    books = {}
    books_dir = Path("books")
    
    if not books_dir.exists():
        return books
    
    for book_path in books_dir.iterdir():
        if not book_path.is_dir():
            continue
        
        cards_path = book_path / "cards"
        if not cards_path.exists():
            continue
        
        # 读取书名
        info_path = book_path / "info.json"
        book_title = book_path.name
        if info_path.exists():
            with open(info_path, 'r', encoding='utf-8') as f:
                info = json.load(f)
                book_title = info.get("title", book_path.name)
        
        books[book_title] = []
        
        # 加载卡片
        for card_file in cards_path.glob("*.json"):
            with open(card_file, 'r', encoding='utf-8') as f:
                card_data = json.load(f)
                card_data["_book_title"] = book_title
                books[book_title].append(card_data)
    
    return books


def main(page: ft.Page):
    page.title = "卡片阅读器"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 700
    page.window_height = 800
    page.padding = 20
    
    # 加载数据
    books = load_books_grouped()
    all_cards = load_all_cards()
    
    if not all_cards:
        page.add(ft.Text("📭 没有找到卡片，请先在主程序导入卡片", size=16))
        page.update()
        return
    
    total = len(all_cards)
    current_index = 0
    current_book = None
    current_book_cards = []
    
    # 当前选择的书籍索引
    selected_book_index = 0
    book_names = list(books.keys())
    
    # 更新为单本书模式
    def set_book_by_index(index):
        nonlocal current_book, current_book_cards, current_index, selected_book_index
        if book_names:
            selected_book_index = index
            current_book = book_names[index]
            current_book_cards = books[current_book]
            current_index = 0
            update_display()
    
    # 当前卡片数据
    def get_current_card():
        return current_book_cards[current_index]
    
    # 卡片显示区域 - 使用更大字体
    card_type_text = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    book_title_text = ft.Text(size=14, color=ft.colors.GREY_400)
    divider = ft.Divider()
    summary_text = ft.Text(size=16, selectable=True)
    key_points_text = ft.Text(size=14, color=ft.colors.GREY_300)
    extra_text = ft.Text(size=14, color=ft.colors.GREY_400)
    quote_text = ft.Text(size=14, color=ft.colors.LIGHT_BLUE_200, italic=True)
    
    card_content = ft.Column([
        card_type_text,
        book_title_text,
        divider,
        summary_text,
        key_points_text,
        extra_text,
        quote_text,
    ], spacing=12)
    
    card_container = ft.Container(
        content=card_content,
        padding=25,
        bgcolor=ft.colors.GREY_800,
        border_radius=15,
        width=550,
    )
    
    # 进度显示
    progress_text = ft.Text(size=14, color=ft.colors.GREY_400)
    
    # 书籍选择下拉菜单
    def on_book_change(e):
        set_book_by_index(book_dropdown.value)
    
    book_dropdown = ft.Dropdown(
        width=300,
        options=[ft.dropdown.Option(i, name) for i, name in enumerate(book_names)],
        value=0,
        on_change=on_book_change,
        bgcolor=ft.colors.GREY_800,
    )
    
    # 更新卡片显示
    def update_display():
        if not current_book_cards:
            return
        
        card = get_current_card()
        
        card_type = card.get("type", "📄")
        title = card.get("title", "未知")
        card_type_text.value = f"{card_type}：{title}"
        
        book_title = card.get("_book_title", "未知书籍")
        book_title_text.value = f"📖 {book_title}"
        
        summary = card.get("summary", "没有摘要")
        summary_text.value = summary
        
        # 关键点
        key_points = card.get("key_points", [])
        if key_points:
            key_points_text.value = "🔹 " + "\n🔹 ".join(key_points[:5])
            key_points_text.visible = True
        else:
            key_points_text.visible = False
        
        # 概念卡：例子
        if card_type == "概念卡" and "example" in card:
            extra_text.value = f"📌 例子：{card['example'][:100]}"
            extra_text.visible = True
        else:
            extra_text.visible = False
        
        # 角色卡：引用
        if card_type == "角色卡" and "quote" in card:
            quote = card["quote"][:100]
            quote_text.value = f"💬 \"{quote}...\""
            quote_text.visible = True
        else:
            quote_text.visible = False
        
        progress_text.value = f"第 {current_index + 1} / {len(current_book_cards)} 张  |  共 {total} 张卡片"
        page.update()
    
    # 导航函数
    def next_card(e):
        nonlocal current_index
        if current_book_cards and current_index < len(current_book_cards) - 1:
            current_index += 1
            update_display()
    
    def prev_card(e):
        nonlocal current_index
        if current_book_cards and current_index > 0:
            current_index -= 1
            update_display()
    
    # 随机卡片（所有书中随机）
    import random
    def random_card(e):
        nonlocal current_index, current_book_cards, selected_book_index
        random_index = random.randint(0, total - 1)
        random_card_data = all_cards[random_index]
        
        # 找到对应的书
        target_book = random_card_data.get("_book_title", "")
        if target_book in books:
            selected_book_index = book_names.index(target_book)
            book_dropdown.value = selected_book_index
            current_book = target_book
            current_book_cards = books[current_book]
            # 找到卡片在书中的索引
            for i, card in enumerate(current_book_cards):
                if card.get("title") == random_card_data.get("title"):
                    current_index = i
                    break
            update_display()
    
    # 键盘事件
    def on_keyboard(e: ft.KeyboardEvent):
        if e.key == "Arrow Right":
            next_card(e)
        elif e.key == "Arrow Left":
            prev_card(e)
        elif e.key == "R":
            random_card(e)
    
    page.on_keyboard_event = on_keyboard
    
    # 按钮
    btn_prev = ft.IconButton(icon=ft.icons.ARROW_BACK, icon_size=36, on_click=prev_card, tooltip="上一张 (←)")
    btn_next = ft.IconButton(icon=ft.icons.ARROW_FORWARD, icon_size=36, on_click=next_card, tooltip="下一张 (→)")
    btn_random = ft.IconButton(icon=ft.icons.SHUFFLE, icon_size=36, on_click=random_card, tooltip="随机 (R)")
    
    # 底部信息
    info_text = ft.Text("← → 切换卡片 | R 随机卡片", size=12, color=ft.colors.GREY_500)
    
    # 初始化第一本书
    if book_names:
        set_book_by_index(0)
    
    # 布局
    page.add(
        ft.Column([
            ft.Text("📇 卡片阅读器", size=28, weight=ft.FontWeight.BOLD),
            ft.Text(f"共 {total} 张卡片，{len(books)} 本书", size=14, color=ft.colors.GREY_400),
            ft.Container(height=10),
            ft.Row([ft.Text("选择书籍：", size=14), book_dropdown], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=20),
            ft.Row([card_container], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=20),
            ft.Row([btn_prev, btn_random, btn_next], alignment=ft.MainAxisAlignment.CENTER, spacing=30),
            ft.Container(height=15),
            ft.Row([progress_text], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=10),
            ft.Row([info_text], alignment=ft.MainAxisAlignment.CENTER),
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
    )
    
    update_display()


if __name__ == "__main__":
    ft.app(target=main)