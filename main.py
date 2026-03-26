import os
import json
import re
from pathlib import Path
import flet as ft

def sanitize_filename(name):
    return re.sub(r'[<>:"/\\|?*]', '_', name)

# ============== 卡片组件 ==============
class CardWidget(ft.Container):
    def __init__(self, card_data, on_delete=None):
        super().__init__()
        self.card_data = card_data
        self.on_delete = on_delete
        
        card_type = card_data.get("type", "📄")
        title = card_data.get("title", "未知")
        summary = card_data.get("summary", "")
        source = card_data.get("source", {})
        book_title = source.get("title", "未知书籍")
        
        # 卡片颜色
        colors = {
            "角色卡": ft.colors.TEAL_700,
            "概念卡": ft.colors.ORANGE_800,
            "事件卡": ft.colors.BLUE_800,
            "观点卡": ft.colors.PURPLE_800,
        }
        bg_color = colors.get(card_type, ft.colors.GREY_800)
        
        # 构建卡片内容
        content = ft.Column([
            ft.Text(f"{card_type}：{title}", weight=ft.FontWeight.BOLD, size=12),
            ft.Text(book_title, size=9, color=ft.colors.GREY_400),
            ft.Divider(height=1),
            ft.Text(summary[:100], size=10),
        ])
        
        # 关键点
        if "key_points" in card_data and card_data["key_points"]:
            points = card_data["key_points"][:3]
            content.controls.append(
                ft.Text("🔹 " + "\n🔹 ".join(points), size=9, color=ft.colors.GREY_300)
            )
        
        # 概念卡：例子
        if card_type == "概念卡" and "example" in card_data:
            content.controls.append(
                ft.Text(f"📌 {card_data['example'][:60]}", size=9, color=ft.colors.GREY_400)
            )
        
        # 角色卡：引用
        if card_type == "角色卡" and "quote" in card_data:
            quote = card_data["quote"][:60]
            content.controls.append(
                ft.Text(f"💬 \"{quote}...\"", size=9, color=ft.colors.LIGHT_BLUE_200, italic=True)
            )
        
        # 删除按钮
        self.delete_btn = ft.IconButton(
            icon=ft.icons.CLOSE,
            icon_size=16,
            icon_color=ft.colors.RED_400,
            on_click=self.delete_card,
            visible=False,
        )
        
        # 卡片主体
        self.card_content = ft.Container(
            content=content,
            padding=10,
            bgcolor=bg_color,
            border_radius=10,
            width=260,
        )
        
        # 叠加删除按钮
        self.content = ft.Stack([
            self.card_content,
            ft.Container(
                content=self.delete_btn,
                alignment=ft.alignment.top_right,
                right=5,
                top=5,
            ),
        ])
        
        self.on_hover = self.on_hover_handler
        self.on_click = self.on_click_handler
    
    def on_hover_handler(self, e):
        self.delete_btn.visible = e.data == "true"
        self.update()
    
    def on_click_handler(self, e):
        e.page.show_snack_bar(
            ft.SnackBar(
                content=ft.Text(
                    f"【{self.card_data.get('type', '')}】{self.card_data.get('title', '')}\n"
                    f"{self.card_data.get('summary', '')}"
                ),
                duration=3000,
            )
        )
    
    def delete_card(self, e):
        if self.on_delete:
            self.on_delete(self)


def main(page: ft.Page):
    page.title = "卡片积木 - 跨书自由组合"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 1300
    page.window_height = 800
    page.padding = 0
    
    canvas_cards = []
    drag_data = None
    
    def update_canvas():
        canvas_stack.controls.clear()
        for container, _ in canvas_cards:
            canvas_stack.controls.append(container)
        page.update()
    
    def add_card_to_canvas(card_data, x=50, y=50):
        def on_delete(card):
            for i, (container, c) in enumerate(canvas_cards):
                if c == card:
                    canvas_cards.pop(i)
                    break
            update_canvas()
        
        card = CardWidget(card_data, on_delete=on_delete)
        container = ft.Container(content=card, left=x, top=y)
        canvas_cards.append((container, card))
        update_canvas()
    
    def on_drag_start(e):
        nonlocal drag_data
        drag_data = e.data
        print(f"拖拽开始: {drag_data}")
    
    def on_accept(e):
        nonlocal drag_data
        if drag_data:
            try:
                card_data = json.loads(drag_data)
                add_card_to_canvas(card_data, 100, 100)
                print(f"放置成功: {card_data.get('title', '')}")
            except Exception as err:
                print(f"拖拽失败: {err}")
            drag_data = None
    
    def on_will_accept(e):
        print("拖拽进入")
    
    def on_leave(e):
        print("拖拽离开")
    
    def load_books():
        book_tree.controls.clear()
        
        books_dir = Path("books")
        if not books_dir.exists():
            books_dir.mkdir()
            return
        
        for book_path in books_dir.iterdir():
            if not book_path.is_dir():
                continue
            
            cards_path = book_path / "cards"
            if not cards_path.exists():
                continue
            
            info_path = book_path / "info.json"
            book_title = book_path.name
            if info_path.exists():
                with open(info_path, 'r', encoding='utf-8') as f:
                    info = json.load(f)
                    book_title = info.get("title", book_path.name)
            
            book_header = ft.Container(
                content=ft.Text(f"📖 {book_title}", weight=ft.FontWeight.BOLD, size=14),
                padding=ft.padding.only(top=10, bottom=5),
            )
            book_tree.controls.append(book_header)
            
            for card_file in cards_path.glob("*.json"):
                with open(card_file, 'r', encoding='utf-8') as f:
                    card_data = json.load(f)
                
                card_type = card_data.get("type", "卡片")
                card_title = card_data.get("title", "未知")
                
                draggable = ft.Draggable(
                    group="cards",
                    content=ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.icons.DRAG_HANDLE, size=16, color=ft.colors.GREY_500),
                            ft.Text(f"【{card_type}】{card_title}", size=12),
                        ]),
                        padding=ft.padding.symmetric(horizontal=10, vertical=5),
                        border_radius=5,
                    ),
                    data=json.dumps(card_data, ensure_ascii=False),
                )
                draggable.on_drag_start = on_drag_start
                book_tree.controls.append(draggable)
    
    def add_book(e):
        def create_book(dialog_e):
            book_name = book_input.value
            if not book_name:
                return
            
            books_dir = Path("books")
            folder_name = sanitize_filename(book_name)
            book_path = books_dir / folder_name
            cards_path = book_path / "cards"
            cards_path.mkdir(parents=True, exist_ok=True)
            
            info = {
                "title": book_name,
                "author": "",
                "created_at": str(ft.datetime.datetime.now()),
            }
            with open(book_path / "info.json", 'w', encoding='utf-8') as f:
                json.dump(info, f, ensure_ascii=False, indent=2)
            
            page.close_dialog()
            load_books()
            page.update()
            page.show_snack_bar(ft.SnackBar(content=ft.Text(f"已添加书籍：{book_name}")))
        
        book_input = ft.TextField(label="书名", autofocus=True)
        page.dialog = ft.AlertDialog(
            title=ft.Text("添加书籍"),
            content=book_input,
            actions=[
                ft.TextButton("取消", on_click=lambda e: page.close_dialog()),
                ft.TextButton("创建", on_click=create_book),
            ],
        )
        page.dialog.open = True
        page.update()
    
    def save_combo(e):
        def do_save(dialog_e):
            name = combo_input.value
            if not name:
                return
            
            combo_data = {
                "name": name,
                "created_at": str(ft.datetime.datetime.now()),
                "cards": []
            }
            
            for container, card in canvas_cards:
                combo_data["cards"].append({
                    "title": card.card_data.get("title", ""),
                    "book": card.card_data.get("source", {}).get("title", "未知"),
                    "x": container.left,
                    "y": container.top,
                    "data": card.card_data,
                })
            
            combos_dir = Path("combos")
            combos_dir.mkdir(exist_ok=True)
            filename = combos_dir / f"{name}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(combo_data, f, ensure_ascii=False, indent=2)
            
            page.close_dialog()
            page.show_snack_bar(ft.SnackBar(content=ft.Text(f"已保存组合：{name}")))
        
        combo_input = ft.TextField(label="组合名称", autofocus=True)
        page.dialog = ft.AlertDialog(
            title=ft.Text("保存组合"),
            content=combo_input,
            actions=[
                ft.TextButton("取消", on_click=lambda e: page.close_dialog()),
                ft.TextButton("保存", on_click=do_save),
            ],
        )
        page.dialog.open = True
        page.update()
    
    def load_combo(e):
        combos_dir = Path("combos")
        if not combos_dir.exists():
            page.show_snack_bar(ft.SnackBar(content=ft.Text("还没有保存的组合")))
            return
        
        combo_files = list(combos_dir.glob("*.json"))
        if not combo_files:
            page.show_snack_bar(ft.SnackBar(content=ft.Text("还没有保存的组合")))
            return
        
        def do_load(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                combo_data = json.load(f)
            
            canvas_cards.clear()
            
            for card_info in combo_data.get("cards", []):
                card_data = card_info.get("data", {})
                if card_data:
                    add_card_to_canvas(card_data, card_info.get("x", 50), card_info.get("y", 50))
            
            page.close_dialog()
            page.show_snack_bar(ft.SnackBar(content=ft.Text(f"已加载组合：{combo_data.get('name', '')}")))
        
        list_view = ft.Column(height=300, width=300)
        for f in combo_files:
            with open(f, 'r', encoding='utf-8') as fp:
                data = json.load(fp)
                name = data.get("name", f.stem)
            list_view.controls.append(
                ft.TextButton(
                    text=name,
                    on_click=lambda e, filename=f: do_load(filename),
                )
            )
        
        page.dialog = ft.AlertDialog(
            title=ft.Text("加载组合"),
            content=list_view,
            actions=[ft.TextButton("关闭", on_click=lambda e: page.close_dialog())],
        )
        page.dialog.open = True
        page.update()
    
    def clear_canvas(e):
        canvas_cards.clear()
        update_canvas()
        page.show_snack_bar(ft.SnackBar(content=ft.Text("画布已清空")))
    
    def show_help(e):
        help_text = """
📖 使用说明

【添加书籍】
点击「添加书籍」，输入书名

【导入卡片】
打开 import_cards.py，粘贴 AI 返回的 JSON

【使用卡片】
- 从左侧拖拽卡片到画布
- 点击卡片可查看详情
- 卡片悬停显示删除按钮

【保存组合】
- 在画布上摆放好卡片
- 点击「保存组合」，输入名称

【跨书玩法】
把不同书的卡片拖到同一画布，自由组合！
        """
        page.dialog = ft.AlertDialog(
            title=ft.Text("使用说明"),
            content=ft.Text(help_text),
            actions=[ft.TextButton("关闭", on_click=lambda e: page.close_dialog())],
        )
        page.dialog.open = True
        page.update()
    
    # ========== 构建界面 ==========
    
    # 左侧书籍树
    book_tree = ft.Column()
    book_tree.scroll = ft.ScrollMode.AUTO
    
    left_panel = ft.Container(
        content=ft.Column([
            ft.Text("📚 我的书库", size=16, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            book_tree,
        ]),
        width=320,
        padding=10,
        bgcolor=ft.colors.GREY_900,
    )
    
    # 右侧画布
    canvas_stack = ft.Stack()
    
    drag_target = ft.DragTarget(
        group="cards",
        content=ft.Container(
            content=canvas_stack,
            bgcolor=ft.colors.GREY_800,
            expand=True,
        ),
        on_accept=on_accept,
        on_will_accept=on_will_accept,
        on_leave=on_leave,
    )
    
    # 工具栏
    toolbar_row = ft.Row([
        ft.IconButton(icon=ft.icons.LIBRARY_ADD, on_click=add_book),
        ft.VerticalDivider(),
        ft.IconButton(icon=ft.icons.SAVE, on_click=save_combo),
        ft.IconButton(icon=ft.icons.FOLDER_OPEN, on_click=load_combo),
        ft.IconButton(icon=ft.icons.DELETE, on_click=clear_canvas),
        ft.VerticalDivider(),
        ft.IconButton(icon=ft.icons.HELP, on_click=show_help),
    ])
    
    toolbar_container = ft.Container(content=toolbar_row, padding=10)
    
    # 主布局
    main_row = ft.Row([
        left_panel,
        ft.VerticalDivider(),
        drag_target,
    ])
    main_row.expand = True
    
    main_layout = ft.Column([
        toolbar_container,
        ft.Divider(),
        main_row,
    ])
    main_layout.expand = True
    
    page.add(main_layout)
    
    load_books()
    page.update()

if __name__ == "__main__":
    ft.app(target=main)